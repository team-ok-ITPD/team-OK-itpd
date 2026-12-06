# [Backend Dev] Shared AI credentials must preserve personal overrides
import json
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import MagicMock, patch

from django.test import TestCase, override_settings

from .agents import AgentError, api_credentials, ask_agent, save_key
from .models import User


@override_settings(DEBUG_GYM_AGENT_KEY="shared-test-token",
                   DEBUG_GYM_AGENT_PROVIDER="openrouter",
                   DEBUG_GYM_AGENT_MODEL="example/model")
class PlatformAgentTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("professor@example.test", "Professor", role="professor")
        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        override = override_settings(DEBUG_GYM_KEY_FILE=Path(self.directory.name) / "key")
        override.enable()
        self.addCleanup(override.disable)

    @patch("core.agents.urlopen")
    def test_shared_provider_routes_key_and_model(self, transport):
        response = MagicMock()
        response.read.return_value = json.dumps({
            "choices": [{"message": {"content": '{"ok": true}'}}],
        }).encode()
        transport.return_value.__enter__.return_value = response
        self.assertEqual(ask_agent(self.user, "Connection check", {}), {"ok": True})
        request = transport.call_args.args[0]
        self.assertEqual(request.full_url, "https://openrouter.ai/api/v1/chat/completions")
        self.assertEqual(request.get_header("Authorization"), "Bearer shared-test-token")
        self.assertEqual(json.loads(request.data)["model"], "example/model")

    def test_personal_key_and_provider_take_precedence(self):
        save_key(self.user, "personal-test-token", "openai", model="personal-model")
        self.assertEqual(api_credentials(self.user, with_config=True),
                         ("personal-test-token", "openai", "", "personal-model"))
        save_key(self.user, "")
        self.assertEqual(api_credentials(self.user), ("shared-test-token", "openrouter"))

    @override_settings(DEBUG_GYM_AGENT_KEY="")
    def test_missing_shared_key_requires_configuration(self):
        with self.assertRaisesMessage(AgentError, "Add your API key"):
            api_credentials(self.user)

    @override_settings(DEBUG_GYM_AGENT_PROVIDER="platform")
    def test_existing_custom_endpoint_configuration_is_preserved(self):
        self.assertEqual(api_credentials(self.user), ("shared-test-token", "platform"))
