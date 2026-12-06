# [Backend Dev] Check account SMTP authentication without sending email
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.mail import get_connection
from django.core.management.base import BaseCommand, CommandError
from django.core.validators import URLValidator


class Command(BaseCommand):
    help = "Check account SMTP configuration and authentication without sending mail."

    def handle(self, *args, **options):
        if not settings.ACCOUNT_EMAIL_ENABLED:
            raise CommandError("Set DJANGO_ACCOUNT_EMAIL_ENABLED=1.")
        try:
            URLValidator(schemes=["http", "https"])(settings.ACCOUNT_PUBLIC_URL)
        except ValidationError:
            raise CommandError("Set DJANGO_ACCOUNT_PUBLIC_URL to the reachable application origin.") from None
        if settings.EMAIL_BACKEND != "django.core.mail.backends.smtp.EmailBackend":
            raise CommandError("This check requires Django's SMTP email backend.")
        if not all((
            settings.EMAIL_HOST, settings.EMAIL_HOST_USER,
            settings.EMAIL_HOST_PASSWORD, settings.DEFAULT_FROM_EMAIL,
        )):
            raise CommandError("Configure SMTP host, user, password and sender privately.")
        try:
            with get_connection() as connection:
                if connection.connection is None:
                    raise RuntimeError("SMTP connection unavailable")
        except Exception:
            raise CommandError(
                "SMTP connection/authentication failed. Check network access, TLS, "
                "SMTP login and App Password. Provider details are hidden."
            ) from None
        self.stdout.write(self.style.SUCCESS(
            "SMTP authentication succeeded. No email was sent; "
            "verify delivery separately with Send access link."
        ))
