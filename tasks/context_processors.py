"""
Context Processors — Smart Task Manager
Provides global task statistics to all templates.
"""

from django.utils import timezone


def task_stats_processor(request):
    """
    Injects task statistics into every template context for authenticated users.
    Used by the sidebar to show live counts.
    """
    if request.user.is_authenticated:
        from .models import Task
        today = timezone.localtime(timezone.now()).date()
        
        user_tasks = Task.objects.filter(user=request.user, is_archived=False)
        
        stats = {
            'sidebar_total': user_tasks.count(),
            'sidebar_pending': user_tasks.filter(status='pending').count(),
            'sidebar_completed': user_tasks.filter(status='completed').count(),
            'sidebar_overdue': user_tasks.filter(
                due_date__lt=timezone.now(), status__in=['pending', 'in_progress']
            ).count(),
            'sidebar_today': user_tasks.filter(
                due_date__date=today
            ).count(),
            'sidebar_favourite': user_tasks.filter(is_favourite=True).count(),
            'sidebar_archived': Task.objects.filter(user=request.user, is_archived=True).count(),
        }
        return stats
    return {}
