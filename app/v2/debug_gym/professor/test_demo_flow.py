# [Professor Dev] Demonstration regressions for upload, assignment, hidden tests and AI rules
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from core.agents import AgentError, ask_agent, save_key
from core.models import Assignment, Bug, StudyGroup, WorkspacePairingCode, WorkspaceSession
from core.projects import HIDDEN_ROOT, project_files, verification_files
from professor import tests as workflow
from professor.agent_tasks import generate
from student.workspaces import write_workspace

SOURCE = "def count_zeros(items):\n    return items[1:].count(0)\n"
SAMPLES = """from main import count_zeros
def test_regular(): assert count_zeros([1, 0]) == 1
def test_empty(): assert count_zeros([]) == 0
def test_none(): assert count_zeros([1, 2]) == 0
"""
HIDDEN = """from main import count_zeros
# PRIVATE_BACKEND_CASE
def test_first(): assert count_zeros([0, 1]) == 1
def test_all(): assert count_zeros([0, 0]) == 2
"""


class DemoFlowTests(TestCase):
    assignment = workflow.TeachingWorkflowTests.assignment
    project_upload = staticmethod(workflow.TeachingWorkflowTests.project_upload)

    def setUp(self):
        workflow.TeachingWorkflowTests.setUp(self)
        self.bug.buggy_code = SOURCE
        self.bug.entry_file = "main.py"
        self.bug.project_files = {"main.py": SOURCE, "test_samples.py": SAMPLES}
        self.bug.hidden_tests = {"test_samples.py": HIDDEN}
        self.bug.save()

    def test_zip_import_keeps_hidden_archive_separate(self):
        response = self.client.post(reverse("professor:create"), {
            "title": "Imported demo", "language": "python",
            "project": self.project_upload(self.bug.project_files),
            "hidden_tests": self.project_upload(self.bug.hidden_tests),
        })
        self.assertEqual(response.status_code, 302)
        imported = Bug.objects.get(title="Imported demo")
        self.assertEqual(imported.visible_test_count, 3)
        self.assertEqual(imported.hidden_test_count, 2)
        self.assertNotIn("PRIVATE_BACKEND_CASE", json.dumps(project_files(imported)))
        self.assertIn("PRIVATE_BACKEND_CASE", json.dumps(verification_files(imported)))

    def test_hidden_archive_rejects_source_paths_and_duplicate_visible_contents(self):
        for hidden in ({"main.py": SOURCE}, {"../test_escape.py": HIDDEN}, {"test_copy.py": SAMPLES}, {"wrong.test.js": "test('case',()=>{});"}):
            response = self.client.post(reverse("professor:create"), {
                "title": "Invalid import", "language": "python",
                "project": self.project_upload(self.bug.project_files),
                "hidden_tests": self.project_upload(hidden),
            })
            self.assertEqual(response.status_code, 200)
            self.assertTrue(response.context["form"].errors)
        self.assertFalse(Bug.objects.filter(title="Invalid import").exists())

    def test_both_groups_can_receive_independent_assignments(self):
        other = StudyGroup.objects.create(name="Second active", professor=self.teacher)
        url = reverse("professor:catalog-assign", args=[self.bug.pk])
        for group, due in ((self.group, ""), (other, "2027-01-01T12:00")):
            response = self.client.post(url, {"group": group.pk, "deadline": due})
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()["redirect"], reverse("professor:group", args=[group.pk]))
        self.assertIsNone(self.group.assignments.get().deadline)
        self.assertIsNotNone(other.assignments.get().deadline)

    def test_inactive_group_is_not_offered_or_assignable(self):
        self.group.is_active = False
        self.group.save()
        page = self.client.get(reverse("professor:bug", args=[self.bug.pk]))
        self.assertFalse(page.context["groups"].exists())
        response = self.client.post(reverse("professor:catalog-assign", args=[self.bug.pk]), {"group": self.group.pk})
        self.assertEqual(response.status_code, 400)
        self.assertFalse(Assignment.objects.exists())

    def test_reassign_closed_exercise_starts_new_round_and_retains_old_results(self):
        old = self.assignment()
        old.status = "closed"
        old.save()
        from core.models import Submission
        attempt = Submission.objects.create(assignment=old, bug=self.bug, student=self.student, submitted_code="historical")
        response = self.client.post(reverse("professor:catalog-assign", args=[self.bug.pk]), {"group": self.group.pk})
        self.assertEqual(response.status_code, 200)
        old.refresh_from_db()
        self.assertTrue(old.is_withdrawn)
        current = self.group.assignments.get(is_withdrawn=False)
        self.assertNotEqual(old.pk, current.pk)
        self.assertEqual(current.status, "active")
        self.assertTrue(old.submissions.filter(pk=attempt.pk).exists())

    def test_foreign_public_copy_retains_hidden_suite_without_student_disclosure(self):
        self.bug.created_by = self.other
        self.bug.visibility = "public"
        self.bug.save()
        self.client.post(reverse("professor:catalog-assign", args=[self.bug.pk]), {"group": self.group.pk})
        assignment = Assignment.objects.get()
        self.assertEqual(assignment.bug.hidden_tests, self.bug.hidden_tests)
        self.client.force_login(self.student)
        page = self.client.get(reverse("student:assignment_workspace", args=[assignment.pk]))
        self.assertContains(page, "3 sample test functions")
        self.assertContains(page, "2 hidden verification functions")
        self.assertContains(page, "test_regular")
        self.assertNotContains(page, "PRIVATE_BACKEND_CASE")
        self.assertNotContains(page, "test_first")

    def test_pairing_json_and_browser_workspace_exclude_hidden_tests(self):
        assignment = self.assignment()
        code = WorkspacePairingCode.issue(self.student, self.bug, assignment, "http://localhost/student/")
        response = self.client.post(reverse("ide-pair"), json.dumps({"code": code}), content_type="application/json")
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("PRIVATE_BACKEND_CASE", response.content.decode())
        self.assertNotIn(HIDDEN_ROOT, response.content.decode())
        with TemporaryDirectory() as directory, override_settings(STUDENT_WORKSPACES_DIR=Path(directory)):
            folder = write_workspace(self.student, self.bug, assignment=assignment, start_code=SOURCE, site_url="http://localhost/")
            text = "\n".join(p.read_text() for p in folder.rglob("*") if p.is_file())
            self.assertNotIn("PRIVATE_BACKEND_CASE", text)
            self.assertTrue((folder/"test_samples.py").exists())

    def token(self, author=False):
        raw = "demo-private-token"
        WorkspaceSession.objects.create(user=self.teacher if author else self.student, bug=self.bug,
            assignment=None if author else self.assignment(), authoring=author, revision=self.bug.revision,
            expires_at=timezone.now()+timezone.timedelta(hours=1), token_digest=hashlib.sha256(raw.encode()).hexdigest())
        return raw

    @patch("core.workspace_api.verify", return_value=(3, 5))
    def test_submission_uses_hidden_backend_results_not_client_counts(self, verify):
        token = self.token()
        response = self.client.post(reverse("ide-submit"), json.dumps({
            "bug": self.bug.pk, "code": "changed", "passed": 999, "total": 999,
        }), content_type="application/json", HTTP_AUTHORIZATION="Bearer "+token)
        self.assertEqual(response.json()["attempt"]["passed"], 3)
        self.assertEqual(response.json()["attempt"]["total"], 5)
        self.assertEqual(verify.call_args.args[0].hidden_tests, self.bug.hidden_tests)
        self.assertNotIn("PRIVATE_BACKEND_CASE", response.content.decode())

    @patch("core.workspace_api.verify", return_value=(0, 2))
    def test_hidden_only_exercise_still_runs_backend_verification(self, verify):
        self.bug.project_files = {"main.py": SOURCE}
        self.bug.save()
        token = self.token()
        response = self.client.post(reverse("ide-submit"), json.dumps({"bug": self.bug.pk, "code": "changed"}),
            content_type="application/json", HTTP_AUTHORIZATION="Bearer "+token)
        self.assertEqual(response.json()["attempt"]["total"], 2)
        verify.assert_called_once()

    def test_author_save_keeps_backend_namespace_out_of_public_files(self):
        self.bug.tests_code = SAMPLES
        self.bug.save()
        token = self.token(author=True)
        response = self.client.post(reverse("ide-submit"), json.dumps({
            "bug": self.bug.pk, "code": SOURCE, "files": verification_files(self.bug),
        }), content_type="application/json", HTTP_AUTHORIZATION="Bearer "+token)
        self.assertEqual(response.status_code, 200)
        self.bug.refresh_from_db()
        self.assertEqual(self.bug.hidden_tests, {"test_samples.py": HIDDEN})
        self.assertNotIn(HIDDEN_ROOT, json.dumps(self.bug.project_files))
        self.assertEqual(self.bug.tests_code, "")

    @patch("professor.agent_tasks.verify", side_effect=[(3, 3), (3, 5)])
    @patch("professor.agent_tasks.ask_agent")
    def test_ai_generation_uses_configured_md_and_separate_test_counts(self, agent, verify):
        agent.return_value = {"title": "Generated", "description": "Count zeros", "entry_file": "main.py",
                              "project_files": self.bug.project_files, "hidden_tests": self.bug.hidden_tests}
        with TemporaryDirectory() as directory:
            path = Path(directory)/"rules.md"
            path.write_text("MD_RULE_MARKER: generate visible examples and hidden checks.")
            with override_settings(DEBUG_GYM_GENERATION_RULES_FILE=path):
                generated = generate(self.teacher, "Topic", "python", 2, visible_test_count=3)
        self.assertEqual(agent.call_args.args[1], "MD_RULE_MARKER: generate visible examples and hidden checks.")
        self.assertEqual(agent.call_args.args[2]["hidden_tests_count"], 2)
        self.assertEqual(agent.call_args.args[2]["visible_tests"], 3)
        self.assertEqual(generated.hidden_test_count, 2)
        self.assertEqual(verify.call_count, 2)

    @patch("professor.agent_tasks.ask_agent")
    def test_missing_md_fails_before_api_request(self, agent):
        with override_settings(DEBUG_GYM_GENERATION_RULES_FILE=Path("missing-demo-rules.md")):
            with self.assertRaisesMessage(AgentError, "rules are unavailable"):
                generate(self.teacher, "Topic", "python", 2)
        agent.assert_not_called()

    @patch("student.ai._opener.open")
    @patch("student.ai.check_endpoint")
    def test_saved_endpoint_and_model_are_used_by_professor(self, check, transport):
        with TemporaryDirectory() as directory, override_settings(DEBUG_GYM_KEY_FILE=Path(directory)/"key"):
            save_key(self.teacher, "fake-demo-key", endpoint="https://gateway.example/v1/chat/completions", model="demo-model")
            transport.return_value.__enter__.return_value.read.return_value = b'{"choices":[{"message":{"content":"{\\"ok\\":true}"}}]}'
            self.assertTrue(ask_agent(self.teacher, "rules", {})["ok"])
        request = transport.call_args.args[0]
        self.assertEqual(request.full_url, "https://gateway.example/v1/chat/completions")
        self.assertEqual(json.loads(request.data)["model"], "demo-model")
        self.assertEqual(request.get_header("Authorization"), "Bearer fake-demo-key")

    @patch("professor.views.ask_agent", return_value={"ok": True})
    def test_saved_connection_check_is_explicit_and_professor_only(self, agent):
        url = reverse("professor:test-agent")
        self.assertEqual(self.client.get(url).status_code, 405)
        response = self.client.post(url, follow=True)
        self.assertContains(response, "API connection successful")
        agent.assert_called_once()
        self.assertEqual(agent.call_args.args[2], {"action": "connection_check"})
        self.client.force_login(self.student)
        self.assertEqual(self.client.post(url).status_code, 403)

    def test_invalid_hidden_configuration_is_a_safe_verification_error(self):
        from core.runtime import RuntimeError, verify
        self.bug.hidden_tests = {"../test_escape.py": "PRIVATE_BACKEND_CASE"}
        with self.assertRaisesMessage(RuntimeError, "configuration is invalid"):
            verify(self.bug, SOURCE)

    @override_settings(DEBUG_GYM_AGENT_KEY="fake-platform-key")
    @patch("core.agents.urlopen")
    def test_connection_errors_are_actionable_without_provider_body_leak(self, transport):
        from io import BytesIO
        from urllib.error import HTTPError
        for status, message in ((401, "rejected the API key"), (404, "not found"), (429, "quota or rate limit")):
            transport.side_effect = HTTPError("https://provider.example", status, "failure", {}, BytesIO(b"DO_NOT_ECHO_SECRET"))
            with self.assertRaisesMessage(AgentError, message) as caught:
                ask_agent(self.other, "Connection check", {})
            self.assertNotIn("DO_NOT_ECHO_SECRET", str(caught.exception))
