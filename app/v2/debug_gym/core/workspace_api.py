# [Backend Dev] Scoped IDE sessions, verified submissions and author snapshots
from datetime import timedelta
import hashlib
import json
import re
import secrets

from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import F
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.views.decorators.debug import sensitive_variables
from django.conf import settings

from .models import Assignment, Bug, Submission, User, WorkspacePairingCode, WorkspaceSession
from .projects import ProjectError, entry_path, project_files, python_test_files, validate_project, split_author_files
from .bridge import ensure_ide_relay, ide_server_url, site_url
from .runtime import IdeError, RuntimeError, open_workspace, verify_submission
from app.adel_b.bugs.verification import VerificationBusy


def session_allowed(session):
    user, bug = session.user, session.bug
    if not user.is_active or session.expires_at <= timezone.now():
        return False
    if session.authoring:
        return user.role == User.Role.PROFESSOR and bug.created_by_id == user.pk
    if user.role != User.Role.STUDENT:
        return False
    if session.assignment_id:
        assignment = session.assignment
        # Match the website's counted attempt (DEC-022), not merely the newest.
        counted = Submission.objects.filter(
            student=user, assignment=assignment,
        ).order_by(F("tests_passed").desc(nulls_last=True), "-submitted_at", "-pk").first()
        return (
            assignment.bug_id == bug.pk
            and not assignment.is_withdrawn
            and assignment.groups.filter(students=user).exists()
            and assignment.status == Assignment.Status.ACTIVE
            and (assignment.deadline is None or assignment.deadline >= timezone.now())
            and (counted is None or counted.status != Submission.Status.GRADED)
        )
    return bug.visibility == Bug.Visibility.PUBLIC or bug.created_by_id == user.pk


@csrf_exempt
@require_POST
@sensitive_variables()
def pair(request):
    if len(request.body) > 1024:
        return JsonResponse({"error": "Invalid pairing request."}, status=400)
    try:
        payload = json.loads(request.body)
        code = payload["code"]
        if not isinstance(code, str):
            raise ValueError
        code = re.sub(r"[\s-]", "", code).upper()
        if not re.fullmatch(r"[0-9A-F]{24}", code):
            raise ValueError
    except (json.JSONDecodeError, KeyError, TypeError, ValueError):
        return JsonResponse({"error": "Enter a valid pairing code."}, status=400)

    now = timezone.now()
    token = secrets.token_urlsafe(32)
    with transaction.atomic():
        pairing = (
            WorkspacePairingCode.objects.select_for_update()
            .select_related("user", "bug", "assignment")
            .filter(code_digest=WorkspacePairingCode.digest(code))
            .first()
        )
        if pairing is None or pairing.used_at is not None or pairing.expires_at <= now:
            return JsonResponse(
                {"error": "This pairing code is invalid, expired, or already used."}, status=401
            )

        if pairing.bug.language.lower() not in ("python", "python3", "python 3"):
            return JsonResponse({"error": "Local VS Code pairing currently supports Python exercises only."}, status=400)

        files = project_files(pairing.bug)
        try:
            validate_project(files, entry_path(pairing.bug))
        except ProjectError as error:
            return JsonResponse({"error": str(error)}, status=400)

        session = WorkspaceSession(
            user=pairing.user,
            bug=pairing.bug,
            assignment=pairing.assignment,
            revision=pairing.bug.revision,
            expires_at=now + timedelta(hours=8),
        )
        if not session_allowed(session):
            pairing.used_at = now
            pairing.save(update_fields=("used_at",))
            return JsonResponse({"error": "You no longer have access to this exercise."}, status=403)

        latest = pairing.bug.submissions.filter(
            student=pairing.user, assignment=pairing.assignment
        ).order_by("-submitted_at", "-pk").first()
        if latest:
            files[entry_path(pairing.bug)] = latest.submitted_code

        session.token_digest = hashlib.sha256(token.encode()).hexdigest()
        session.save()
        pairing.used_at = now
        pairing.save(update_fields=("used_at",))

    entry = entry_path(pairing.bug)
    test_files = python_test_files(files)
    return JsonResponse({
        "token": token,
        "site": pairing.site_url,
        "exercise": {
            "id": pairing.bug_id,
            "title": pairing.assignment.title if pairing.assignment else pairing.bug.title,
            "language": "python",
            "entryFile": entry,
            "tests": bool(test_files),
            "testRoot": entry.rsplit("/", 1)[0] if "/" in entry else ".",
            "revision": pairing.bug.revision,
        },
        "files": files,
    })


@login_required
@require_POST
@sensitive_variables()
def launch(request, pk):
    bug = get_object_or_404(Bug, pk=pk)
    authoring = request.POST.get("mode") == "author"
    assignment = None
    if request.POST.get("assignment"):
        raw_pk = request.POST["assignment"]
        if not raw_pk.isdecimal() or len(raw_pk) > 18:
            return JsonResponse({"error": "Invalid assignment."}, status=400)
        assignment = get_object_or_404(Assignment, pk=raw_pk, bug=bug)
    session = WorkspaceSession(
        user=request.user, bug=bug, assignment=assignment, authoring=authoring,
        revision=bug.revision, expires_at=timezone.now() + timedelta(hours=8),
    )
    if not session_allowed(session):
        return JsonResponse({"error": "This workspace is not available to your account."}, status=403)
    token = secrets.token_urlsafe(32)
    previous = WorkspaceSession.objects.filter(
        user=request.user, bug=bug, assignment=assignment,
        authoring=authoring, revision=bug.revision, expires_at__gt=timezone.now(),
    ).order_by("-pk").first()
    if previous:
        try:
            config = json.loads(
                (settings.DEBUG_GYM_WORKSPACES_DIR / str(previous.pk) / ".debug-gym/config.json").read_text(),
            )
            previous_token = config["token"]
            if hashlib.sha256(previous_token.encode()).hexdigest() == previous.token_digest:
                session, token = previous, previous_token
        except (OSError, ValueError, KeyError, TypeError):
            pass
    session.token_digest = hashlib.sha256(token.encode()).hexdigest()
    session.save()
    port = int(request.get_port())
    try:
        url = open_workspace(session, token, server_url=ide_server_url(port), site_url=site_url(request))
        # Development on Linux: let the container reach this server (see core/bridge.py).
        ensure_ide_relay(port)
    except (IdeError, ProjectError, OSError) as error:
        session.delete()
        return JsonResponse({"error": str(error)}, status=503)
    return JsonResponse({"url": url})


@csrf_exempt
@require_POST
@sensitive_variables()
def submit(request):
    authorization = request.headers.get("Authorization", "")
    if not authorization.startswith("Bearer "):
        return JsonResponse({"error": "A workspace token is required."}, status=401)
    token = authorization[7:]
    session = WorkspaceSession.objects.select_related("user", "bug", "assignment").filter(
        token_digest=hashlib.sha256(token.encode()).hexdigest(), expires_at__gt=timezone.now(),
    ).first()
    if session is None or not session_allowed(session):
        return JsonResponse({"error": "Workspace access expired or the assignment is closed."}, status=403)
    try:
        if len(request.body) > 6_000_000:
            raise ProjectError("The workspace snapshot exceeds the upload limit.")
        data = json.loads(request.body)
        code = data["code"]
        if not isinstance(code, str) or len(code.encode()) > 500_000:
            raise ProjectError("The source file exceeds the size limit.")
        if str(data.get("bug")) != str(session.bug_id):
            raise ProjectError("This token belongs to a different exercise.")
        digest = hashlib.sha256(request.body).hexdigest()
        if digest == session.last_request:
            return JsonResponse(session.last_response)
        if session.authoring:
            files = validate_project(data["files"], entry_path(session.bug), allow_hidden=True)
            visible_files, hidden_files = split_author_files(files, entry_path(session.bug), session.bug.language.lower())
            if files[entry_path(session.bug)] != code:
                raise ProjectError("The source and project snapshot do not match.")
            passed, total = 0, 0
        elif (
            session.bug.language.lower() in ("python", "python3", "python 3")
            and not python_test_files(project_files(session.bug))
            and not session.bug.hidden_tests
        ):
            passed, total = None, None
        else:
            passed, total = verify_submission(session.bug, code)
        with transaction.atomic():
            # Serialized tokens make retries idempotent; recheck deadlines after tests.
            session = WorkspaceSession.objects.select_for_update().select_related(
                "user", "assignment",
            ).get(pk=session.pk)
            bug = Bug.objects.select_for_update().get(pk=session.bug_id)
            session.bug = bug
            if digest == session.last_request:
                return JsonResponse(session.last_response)
            if not session_allowed(session):
                return JsonResponse({"error": "The assignment closed while the tests ran."}, status=403)
            if session.revision != bug.revision:
                return JsonResponse({"error": "The exercise changed. Reopen it from the website."}, status=409)
            if session.authoring:
                bug.project_files = visible_files
                bug.hidden_tests = hidden_files
                bug.tests_code = ""
                bug.buggy_code = code
                bug.revision += 1
                bug.save(update_fields=("project_files", "hidden_tests", "tests_code", "buggy_code", "revision", "updated_at"))
                session.revision = bug.revision
                result = {"saved": True, "revision": bug.revision}
            else:
                submission = Submission.objects.create(
                    student=session.user, assignment=session.assignment, bug=bug,
                    submitted_code=code, tests_passed=passed, tests_total=total,
                )
                attempt = {"id": submission.pk, "verified": total is not None}
                if total is not None:
                    attempt.update({"passed": passed, "total": total, "solved": passed == total})
                result = {"attempt": attempt}
            session.last_request = digest
            session.last_response = result
            session.save(update_fields=("last_request", "last_response", "revision"))
        return JsonResponse(result)
    except (ValueError, KeyError, TypeError) as error:
        message = str(error) if isinstance(error, (ProjectError, RuntimeError)) else "Invalid workspace snapshot."
        return JsonResponse({"error": message}, status=400)
    except VerificationBusy as error:
        return JsonResponse({"error": str(error)}, status=503)
