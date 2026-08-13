"""
Accounts App Models — Smart Task Manager
User profile with avatar and bio.
"""

from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
import os


def user_avatar_path(instance, filename):
    """Upload path: media/avatars/user_<id>/<filename>"""
    ext = filename.split('.')[-1]
    return f'avatars/user_{instance.user.id}/avatar.{ext}'


class Profile(models.Model):
    """Extended user profile with avatar and additional info."""
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    avatar = models.ImageField(upload_to=user_avatar_path, blank=True, null=True)
    bio = models.TextField(max_length=300, blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    dark_mode = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Profile of {self.user.username}"

    @property
    def get_avatar_url(self):
        """Returns avatar URL or default placeholder."""
        if self.avatar and os.path.isfile(self.avatar.path):
            return self.avatar.url
        return None


@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    """Automatically create or save profile when User is created/saved."""
    if created:
        Profile.objects.create(user=instance)
    else:
        if hasattr(instance, 'profile'):
            instance.profile.save()
        else:
            Profile.objects.create(user=instance)
