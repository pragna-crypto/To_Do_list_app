"""
Tasks App Models — Smart Task Manager
Defines Category and Task models with full feature support.
"""

from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.urls import reverse


class Category(models.Model):
    """Task category model — user-specific categories with color coding."""
    
    COLOR_CHOICES = [
        ('#6366f1', 'Indigo'),
        ('#8b5cf6', 'Violet'),
        ('#ec4899', 'Pink'),
        ('#ef4444', 'Red'),
        ('#f97316', 'Orange'),
        ('#eab308', 'Yellow'),
        ('#22c55e', 'Green'),
        ('#06b6d4', 'Cyan'),
        ('#3b82f6', 'Blue'),
        ('#64748b', 'Slate'),
    ]
    
    name = models.CharField(max_length=100)
    color = models.CharField(max_length=10, choices=COLOR_CHOICES, default='#6366f1')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='categories')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']
        unique_together = ['name', 'user']

    def __str__(self):
        return f"{self.name} ({self.user.username})"

    def get_task_count(self):
        return self.tasks.filter(is_archived=False).count()


class Task(models.Model):
    """
    Core Task model with all required fields for Smart Task Manager.
    Supports priorities, categories, tags, favourites, and archiving.
    """
    
    PRIORITY_CHOICES = [
        ('high', 'High'),
        ('medium', 'Medium'),
        ('low', 'Low'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
    ]

    # Core fields
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='tasks'
    )
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    due_date = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='pending')
    tags = models.CharField(max_length=255, blank=True, null=True, help_text='Comma-separated tags')

    # User ownership
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tasks')

    # Extra feature flags
    is_favourite = models.BooleanField(default=False)
    is_archived = models.BooleanField(default=False)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} [{self.get_priority_display()}]"

    def get_absolute_url(self):
        return reverse('task_detail', kwargs={'pk': self.pk})

    @property
    def is_overdue(self):
        """Returns True if task is past due date and not completed."""
        if self.due_date and self.status != 'completed':
            return timezone.now() > self.due_date
        return False

    @property
    def is_due_today(self):
        """Returns True if task is due today."""
        if self.due_date:
            today = timezone.localtime(timezone.now()).date()
            due = timezone.localtime(self.due_date).date()
            return due == today
        return False

    @property
    def days_until_due(self):
        """Returns number of days until due date (negative if overdue)."""
        if self.due_date:
            now = timezone.now()
            delta = self.due_date - now
            return delta.days
        return None

    @property
    def tag_list(self):
        """Returns tags as a list."""
        if self.tags:
            return [tag.strip() for tag in self.tags.split(',') if tag.strip()]
        return []

    @property
    def priority_color(self):
        """Returns Bootstrap color class for priority."""
        colors = {
            'high': 'danger',
            'medium': 'warning',
            'low': 'success',
        }
        return colors.get(self.priority, 'secondary')

    @property
    def status_color(self):
        """Returns Bootstrap color class for status."""
        colors = {
            'pending': 'warning',
            'in_progress': 'info',
            'completed': 'success',
        }
        return colors.get(self.status, 'secondary')

    @property
    def completion_percentage(self):
        """Returns a pseudo percentage based on status."""
        percentages = {
            'pending': 0,
            'in_progress': 50,
            'completed': 100,
        }
        return percentages.get(self.status, 0)
