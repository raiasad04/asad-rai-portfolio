"""Safely create an initial administrator account from env vars or CLI arguments."""
import os

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Create the initial admin superuser securely without hardcoded credentials."

    def add_arguments(self, parser):
        parser.add_argument("--username", type=str, default=os.getenv("INITIAL_ADMIN_USERNAME", ""))
        parser.add_argument("--email", type=str, default=os.getenv("INITIAL_ADMIN_EMAIL", ""))
        parser.add_argument("--password", type=str, default=os.getenv("INITIAL_ADMIN_PASSWORD", ""))

    def handle(self, *args, **options):
        User = get_user_model()
        username = (options["username"] or "").strip()
        email = (options["email"] or "").strip()
        password = options["password"] or ""

        if not username or not password:
            raise CommandError(
                "Provide --username and --password (or set INITIAL_ADMIN_USERNAME / INITIAL_ADMIN_PASSWORD)."
            )

        if User.objects.filter(username=username).exists():
            self.stdout.write(self.style.WARNING(f"User '{username}' already exists. Skipping."))
            return

        temp_user = User(username=username, email=email)
        try:
            validate_password(password, user=temp_user)
        except ValidationError as exc:
            raise CommandError("Password does not meet security requirements:\n" + "\n".join(exc.messages)) from exc

        User.objects.create_superuser(username=username, email=email, password=password)
        self.stdout.write(self.style.SUCCESS(f"Administrator '{username}' created successfully."))
