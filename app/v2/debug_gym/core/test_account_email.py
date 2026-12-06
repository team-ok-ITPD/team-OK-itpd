# [Backend Dev] Offline SMTP diagnostics and private-file loading regression tests
from io import StringIO
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import SimpleTestCase, override_settings


@override_settings(
    ACCOUNT_EMAIL_ENABLED=True,
    ACCOUNT_PUBLIC_URL="https://gym.example.com",
    EMAIL_BACKEND="django.core.mail.backends.smtp.EmailBackend",
    EMAIL_HOST="smtp.gmail.com",
    EMAIL_HOST_USER="sender@example.com",
    EMAIL_HOST_PASSWORD="test-only",
    DEFAULT_FROM_EMAIL="sender@example.com",
)
class AccountEmailCheckTests(SimpleTestCase):
    @patch("core.management.commands.check_account_email.get_connection")
    def test_authenticates_without_sending(self, connection):
        output = StringIO()
        call_command("check_account_email", stdout=output)
        connection.return_value.__enter__.assert_called_once()
        connection.return_value.__enter__.return_value.send_messages.assert_not_called()
        self.assertIn("No email was sent", output.getvalue())

    @override_settings(ACCOUNT_EMAIL_ENABLED=False)
    def test_disabled_delivery(self):
        with self.assertRaisesMessage(CommandError, "DJANGO_ACCOUNT_EMAIL_ENABLED"):
            call_command("check_account_email")

    @override_settings(ACCOUNT_PUBLIC_URL="")
    def test_missing_origin(self):
        with self.assertRaisesMessage(CommandError, "DJANGO_ACCOUNT_PUBLIC_URL"):
            call_command("check_account_email")

    @patch("core.management.commands.check_account_email.get_connection")
    def test_provider_errors_are_redacted(self, connection):
        connection.side_effect = RuntimeError("secret credential")
        with self.assertRaises(CommandError) as error:
            call_command("check_account_email")
        self.assertNotIn("secret credential", str(error.exception))


class PrivateEnvironmentFileTests(SimpleTestCase):
    def test_file_loads_without_overriding_process_environment(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "mail.env"
            path.write_text(
                "DJANGO_EMAIL_HOST=file.example.com\n"
                "DJANGO_EMAIL_HOST_PASSWORD='literal${VALUE}'\n",
                encoding="utf-8",
            )
            result = subprocess.run(
                [sys.executable, "-c",
                 "from config import settings; "
                 "assert settings.EMAIL_HOST == 'process.example.com'; "
                 "assert settings.EMAIL_HOST_PASSWORD == 'literal${VALUE}'"],
                cwd=Path(__file__).resolve().parents[1],
                env={
                    **{key: value for key, value in os.environ.items()
                       if not key.startswith("DJANGO_EMAIL_")},
                    "DJANGO_ENV_FILE": str(path),
                    "DJANGO_EMAIL_HOST": "process.example.com",
                },
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, "Private environment loading failed.")

    def test_missing_file_fails_without_exposing_path(self):
        with TemporaryDirectory() as directory:
            private_path = str(Path(directory) / "missing.env")
            result = subprocess.run(
                [sys.executable, "-c", "import config.settings"],
                cwd=Path(__file__).resolve().parents[1],
                env={**os.environ, "DJANGO_ENV_FILE": private_path},
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("existing private environment file", result.stderr)
            self.assertNotIn(private_path, result.stderr)
