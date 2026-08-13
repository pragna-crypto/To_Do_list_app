"""
Management Command: create_superuser_if_not_exists
Automatically creates admin superuser on first run.
Usage: python manage.py create_superuser_if_not_exists
"""

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User


class Command(BaseCommand):
    help = 'Creates a superuser if one does not exist'

    def handle(self, *args, **kwargs):
        username = 'admin'
        email = 'admin@example.com'
        password = 'admin123'

        if not User.objects.filter(username=username).exists():
            user = User.objects.create_superuser(
                username=username,
                email=email,
                password=password,
                first_name='Admin',
                last_name='User',
            )
            self.stdout.write(self.style.SUCCESS(
                f'[SUCCESS] Superuser created: {username} / {password}'
            ))
        else:
            self.stdout.write(self.style.WARNING(
                f'[INFO] Superuser "{username}" already exists.'
            ))
