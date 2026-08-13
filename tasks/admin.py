"""
Tasks Admin — Smart Task Manager
Customized Django admin with filters, search, and bulk actions.
"""

from django.contrib import admin
from django.utils.html import format_html
from .models import Task, Category


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'colored_badge', 'user', 'get_task_count', 'created_at']
    list_filter = ['user', 'color']
    search_fields = ['name', 'user__username']
    ordering = ['name']
    readonly_fields = ['created_at']

    def colored_badge(self, obj):
        return format_html(
            '<span style="background: {}; color: white; padding: 3px 10px; '
            'border-radius: 12px; font-size: 12px;">{}</span>',
            obj.color, obj.color
        )
    colored_badge.short_description = 'Color'

    def get_task_count(self, obj):
        count = obj.tasks.count()
        return format_html('<span style="font-weight:bold;">{}</span>', count)
    get_task_count.short_description = 'Tasks'


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = [
        'title', 'user', 'priority_badge', 'status_badge',
        'category', 'due_date', 'is_favourite', 'is_archived', 'created_at'
    ]
    list_filter = ['priority', 'status', 'is_favourite', 'is_archived', 'category', 'user']
    search_fields = ['title', 'description', 'tags', 'user__username']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'created_at'
    list_per_page = 25

    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'description', 'user'),
        }),
        ('Task Details', {
            'fields': ('category', 'priority', 'status', 'due_date', 'tags'),
        }),
        ('Flags', {
            'fields': ('is_favourite', 'is_archived'),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )

    actions = ['mark_completed', 'mark_pending', 'mark_archived', 'mark_unarchived']

    def priority_badge(self, obj):
        colors = {'high': '#ef4444', 'medium': '#f59e0b', 'low': '#22c55e'}
        color = colors.get(obj.priority, '#64748b')
        return format_html(
            '<span style="background: {}; color: white; padding: 3px 10px; '
            'border-radius: 12px; font-size: 12px;">{}</span>',
            color, obj.get_priority_display()
        )
    priority_badge.short_description = 'Priority'

    def status_badge(self, obj):
        colors = {'pending': '#f59e0b', 'in_progress': '#06b6d4', 'completed': '#22c55e'}
        color = colors.get(obj.status, '#64748b')
        return format_html(
            '<span style="background: {}; color: white; padding: 3px 10px; '
            'border-radius: 12px; font-size: 12px;">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = 'Status'

    # ── Bulk actions
    def mark_completed(self, request, queryset):
        updated = queryset.update(status='completed')
        self.message_user(request, f'{updated} task(s) marked as completed.')
    mark_completed.short_description = '✅ Mark selected as Completed'

    def mark_pending(self, request, queryset):
        updated = queryset.update(status='pending')
        self.message_user(request, f'{updated} task(s) marked as pending.')
    mark_pending.short_description = '⏳ Mark selected as Pending'

    def mark_archived(self, request, queryset):
        updated = queryset.update(is_archived=True)
        self.message_user(request, f'{updated} task(s) archived.')
    mark_archived.short_description = '📦 Archive selected tasks'

    def mark_unarchived(self, request, queryset):
        updated = queryset.update(is_archived=False)
        self.message_user(request, f'{updated} task(s) restored.')
    mark_unarchived.short_description = '♻️ Restore selected tasks'
