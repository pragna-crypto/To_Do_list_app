"""
Tasks App Views — Smart Task Manager
Full CRUD, AJAX actions, dashboard, search, filter, export, and more.
"""

import csv
import json
from datetime import timedelta

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.utils import timezone
from django.db.models import Q, Count
from django.core.paginator import Paginator
import platform, sys

from .models import Task, Category
from .forms import TaskForm, CategoryForm, TaskSearchForm


# ─────────────────────────────────────────────────────────────────────────────
# HOME & DASHBOARD
# ─────────────────────────────────────────────────────────────────────────────

def home(request):
    """Landing page — redirect authenticated users to dashboard."""
    if request.user.is_authenticated:
        return redirect('dashboard')
    return redirect('login')


@login_required
def dashboard(request):
    """
    Main dashboard view with task statistics and chart data.
    Provides: pie, bar, and line chart data via context.
    """
    user = request.user
    now = timezone.now()
    today = timezone.localtime(now).date()

    # ── Base queryset (non-archived tasks for this user)
    tasks = Task.objects.filter(user=user, is_archived=False)

    # ── Statistics cards
    total = tasks.count()
    completed = tasks.filter(status='completed').count()
    pending = tasks.filter(status='pending').count()
    in_progress = tasks.filter(status='in_progress').count()
    overdue = tasks.filter(due_date__lt=now, status__in=['pending', 'in_progress']).count()
    today_tasks = tasks.filter(due_date__date=today).count()
    favourite = tasks.filter(is_favourite=True).count()

    completion_pct = round((completed / total * 100), 1) if total > 0 else 0

    # ── Recent tasks (latest 5)
    recent_tasks = tasks.select_related('category').order_by('-created_at')[:5]

    # ── Today's task list
    todays_task_list = tasks.filter(due_date__date=today).order_by('due_date')[:5]

    # ── Overdue tasks list
    overdue_tasks = tasks.filter(
        due_date__lt=now, status__in=['pending', 'in_progress']
    ).order_by('due_date')[:5]

    # ── Chart data: Pie (Status distribution)
    pie_data = {
        'labels': ['Completed', 'In Progress', 'Pending'],
        'data': [completed, in_progress, pending],
        'colors': ['#22c55e', '#06b6d4', '#f59e0b'],
    }

    # ── Chart data: Bar (Priority distribution)
    bar_data = {
        'labels': ['High', 'Medium', 'Low'],
        'data': [
            tasks.filter(priority='high').count(),
            tasks.filter(priority='medium').count(),
            tasks.filter(priority='low').count(),
        ],
        'colors': ['#ef4444', '#f59e0b', '#22c55e'],
    }

    # ── Chart data: Line (Last 7 days task creation trend)
    line_labels = []
    line_completed = []
    line_created = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        line_labels.append(day.strftime('%d %b'))
        line_created.append(tasks.filter(created_at__date=day).count())
        line_completed.append(tasks.filter(updated_at__date=day, status='completed').count())

    line_data = {
        'labels': line_labels,
        'created': line_created,
        'completed': line_completed,
    }

    # ── Weekly progress (this week Mon–Sun)
    week_start = today - timedelta(days=today.weekday())
    week_end = week_start + timedelta(days=6)
    weekly_total = tasks.filter(due_date__date__range=[week_start, week_end]).count()
    weekly_done = tasks.filter(due_date__date__range=[week_start, week_end], status='completed').count()
    weekly_pct = round((weekly_done / weekly_total * 100), 0) if weekly_total > 0 else 0

    # ── Monthly progress
    monthly_total = tasks.filter(due_date__month=today.month, due_date__year=today.year).count()
    monthly_done = tasks.filter(
        due_date__month=today.month, due_date__year=today.year, status='completed'
    ).count()
    monthly_pct = round((monthly_done / monthly_total * 100), 0) if monthly_total > 0 else 0

    # ── Category stats
    category_stats = Category.objects.filter(user=user).annotate(
        task_count=Count('tasks', filter=Q(tasks__is_archived=False))
    ).order_by('-task_count')[:5]

    context = {
        'total': total,
        'completed': completed,
        'pending': pending,
        'in_progress': in_progress,
        'overdue': overdue,
        'today_tasks': today_tasks,
        'favourite': favourite,
        'completion_pct': completion_pct,
        'recent_tasks': recent_tasks,
        'todays_task_list': todays_task_list,
        'overdue_tasks': overdue_tasks,
        'pie_data': json.dumps(pie_data),
        'bar_data': json.dumps(bar_data),
        'line_data': json.dumps(line_data),
        'weekly_pct': weekly_pct,
        'weekly_total': weekly_total,
        'weekly_done': weekly_done,
        'monthly_pct': monthly_pct,
        'monthly_total': monthly_total,
        'monthly_done': monthly_done,
        'category_stats': category_stats,
        'page_title': 'Dashboard',
    }
    return render(request, 'tasks/dashboard.html', context)


# ─────────────────────────────────────────────────────────────────────────────
# TASK LIST, SEARCH, FILTER
# ─────────────────────────────────────────────────────────────────────────────

@login_required
def task_list(request):
    """Task list with search, filter, sort, and pagination."""
    form = TaskSearchForm(request.GET or None, user=request.user)
    tasks = Task.objects.filter(user=request.user, is_archived=False).select_related('category')

    query = request.GET.get('query', '').strip()
    priority = request.GET.get('priority', '')
    status = request.GET.get('status', '')
    category_id = request.GET.get('category', '')
    sort = request.GET.get('sort', '-created_at')

    # Search
    if query:
        tasks = tasks.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(tags__icontains=query)
        )

    # Filters
    if priority:
        tasks = tasks.filter(priority=priority)
    if status:
        tasks = tasks.filter(status=status)
    if category_id:
        tasks = tasks.filter(category_id=category_id)

    # Sorting
    valid_sorts = ['-created_at', 'created_at', 'due_date', '-due_date', 'title', '-title', 'priority']
    if sort in valid_sorts:
        tasks = tasks.order_by(sort)

    # Pagination — 9 tasks per page
    paginator = Paginator(tasks, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'form': form,
        'page_obj': page_obj,
        'tasks': page_obj,
        'query': query,
        'total_count': tasks.count(),
        'page_title': 'All Tasks',
    }
    return render(request, 'tasks/task_list.html', context)


@login_required
def task_detail(request, pk):
    """Task detail view."""
    task = get_object_or_404(Task, pk=pk, user=request.user)
    return render(request, 'tasks/task_detail.html', {
        'task': task,
        'page_title': task.title,
    })


# ─────────────────────────────────────────────────────────────────────────────
# CREATE, EDIT, DELETE
# ─────────────────────────────────────────────────────────────────────────────

@login_required
def task_create(request):
    """Create a new task."""
    if request.method == 'POST':
        form = TaskForm(request.POST, user=request.user)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()
            messages.success(request, f'✅ Task "<strong>{task.title}</strong>" created successfully!')
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': True, 'redirect': reverse_lazy('task_list')})
            return redirect('task_list')
        else:
            messages.error(request, 'Please fix the errors below.')
    else:
        form = TaskForm(user=request.user)

    return render(request, 'tasks/task_form.html', {
        'form': form,
        'form_title': 'Create New Task',
        'page_title': 'Create Task',
        'submit_text': 'Create Task',
    })


@login_required
def task_edit(request, pk):
    """Edit an existing task."""
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == 'POST':
        form = TaskForm(request.POST, instance=task, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, f'✏️ Task "<strong>{task.title}</strong>" updated successfully!')
            return redirect('task_detail', pk=task.pk)
        else:
            messages.error(request, 'Please fix the errors below.')
    else:
        # Pre-fill datetime-local input
        initial = {}
        if task.due_date:
            local_due = timezone.localtime(task.due_date)
            initial['due_date'] = local_due.strftime('%Y-%m-%dT%H:%M')
        form = TaskForm(instance=task, user=request.user, initial=initial)

    return render(request, 'tasks/task_form.html', {
        'form': form,
        'task': task,
        'form_title': f'Edit Task',
        'page_title': 'Edit Task',
        'submit_text': 'Save Changes',
    })


@login_required
def task_delete(request, pk):
    """Delete a task with confirmation modal (POST only)."""
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == 'POST':
        title = task.title
        task.delete()
        messages.success(request, f'🗑️ Task "<strong>{title}</strong>" deleted.')
        return redirect('task_list')
    return render(request, 'tasks/task_confirm_delete.html', {
        'task': task,
        'page_title': 'Delete Task',
    })


# ─────────────────────────────────────────────────────────────────────────────
# AJAX ACTIONS
# ─────────────────────────────────────────────────────────────────────────────

@login_required
def task_toggle_status(request, pk):
    """AJAX: Toggle task status between pending and completed."""
    if request.method == 'POST':
        task = get_object_or_404(Task, pk=pk, user=request.user)
        if task.status == 'completed':
            task.status = 'pending'
            msg = 'Task marked as pending.'
        else:
            task.status = 'completed'
            msg = 'Task marked as completed! 🎉'
        task.save()
        return JsonResponse({
            'success': True,
            'status': task.status,
            'status_display': task.get_status_display(),
            'message': msg,
            'completion_pct': task.completion_percentage,
        })
    return JsonResponse({'success': False}, status=400)


@login_required
def task_toggle_favourite(request, pk):
    """AJAX: Toggle task favourite status."""
    if request.method == 'POST':
        task = get_object_or_404(Task, pk=pk, user=request.user)
        task.is_favourite = not task.is_favourite
        task.save()
        return JsonResponse({
            'success': True,
            'is_favourite': task.is_favourite,
            'message': '⭐ Added to favourites!' if task.is_favourite else '☆ Removed from favourites.',
        })
    return JsonResponse({'success': False}, status=400)


@login_required
def task_archive(request, pk):
    """AJAX: Archive a task."""
    if request.method == 'POST':
        task = get_object_or_404(Task, pk=pk, user=request.user)
        task.is_archived = True
        task.save()
        return JsonResponse({'success': True, 'message': '📦 Task archived.'})
    return JsonResponse({'success': False}, status=400)


@login_required
def task_restore(request, pk):
    """AJAX: Restore an archived task."""
    if request.method == 'POST':
        task = get_object_or_404(Task, pk=pk, user=request.user)
        task.is_archived = False
        task.save()
        return JsonResponse({'success': True, 'message': '♻️ Task restored.'})
    return JsonResponse({'success': False}, status=400)


# ─────────────────────────────────────────────────────────────────────────────
# SPECIAL TASK VIEWS
# ─────────────────────────────────────────────────────────────────────────────

@login_required
def favourite_tasks(request):
    """View all favourite tasks."""
    tasks = Task.objects.filter(user=request.user, is_favourite=True, is_archived=False)
    paginator = Paginator(tasks, 9)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'tasks/task_list.html', {
        'tasks': page_obj,
        'page_obj': page_obj,
        'page_title': 'Favourite Tasks',
        'list_type': 'favourite',
    })


@login_required
def archived_tasks(request):
    """View all archived tasks."""
    tasks = Task.objects.filter(user=request.user, is_archived=True)
    paginator = Paginator(tasks, 9)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'tasks/task_list.html', {
        'tasks': page_obj,
        'page_obj': page_obj,
        'page_title': 'Archived Tasks',
        'list_type': 'archived',
    })


@login_required
def today_tasks(request):
    """View today's tasks."""
    today = timezone.localtime(timezone.now()).date()
    tasks = Task.objects.filter(user=request.user, is_archived=False, due_date__date=today)
    paginator = Paginator(tasks, 9)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'tasks/task_list.html', {
        'tasks': page_obj,
        'page_obj': page_obj,
        'page_title': "Today's Tasks",
        'list_type': 'today',
    })


@login_required
def overdue_tasks_view(request):
    """View all overdue tasks."""
    tasks = Task.objects.filter(
        user=request.user,
        is_archived=False,
        due_date__lt=timezone.now(),
        status__in=['pending', 'in_progress']
    ).order_by('due_date')
    paginator = Paginator(tasks, 9)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'tasks/task_list.html', {
        'tasks': page_obj,
        'page_obj': page_obj,
        'page_title': 'Overdue Tasks',
        'list_type': 'overdue',
    })


# ─────────────────────────────────────────────────────────────────────────────
# CALENDAR VIEW
# ─────────────────────────────────────────────────────────────────────────────

@login_required
def calendar_view(request):
    """Calendar view — returns task events as JSON for FullCalendar."""
    tasks = Task.objects.filter(user=request.user, is_archived=False).select_related('category')

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        events = []
        for task in tasks:
            if task.due_date:
                color_map = {'high': '#ef4444', 'medium': '#f59e0b', 'low': '#22c55e'}
                events.append({
                    'id': task.pk,
                    'title': task.title,
                    'start': task.due_date.isoformat(),
                    'url': f'/tasks/{task.pk}/',
                    'backgroundColor': color_map.get(task.priority, '#6366f1'),
                    'borderColor': color_map.get(task.priority, '#6366f1'),
                    'extendedProps': {
                        'status': task.status,
                        'priority': task.priority,
                    }
                })
        return JsonResponse(events, safe=False)

    return render(request, 'tasks/calendar.html', {'page_title': 'Calendar View'})


# ─────────────────────────────────────────────────────────────────────────────
# CATEGORY MANAGEMENT
# ─────────────────────────────────────────────────────────────────────────────

@login_required
def category_list(request):
    """List all user categories."""
    categories = Category.objects.filter(user=request.user).annotate(
        task_count=Count('tasks', filter=Q(tasks__is_archived=False))
    )
    return render(request, 'tasks/category_list.html', {
        'categories': categories,
        'page_title': 'Categories',
    })


@login_required
def category_create(request):
    """Create a new category."""
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            cat = form.save(commit=False)
            cat.user = request.user
            cat.save()
            messages.success(request, f'📁 Category "<strong>{cat.name}</strong>" created!')
            return redirect('category_list')
    else:
        form = CategoryForm()
    return render(request, 'tasks/category_form.html', {
        'form': form,
        'form_title': 'Create Category',
        'page_title': 'Create Category',
    })


@login_required
def category_edit(request, pk):
    """Edit a category."""
    category = get_object_or_404(Category, pk=pk, user=request.user)
    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, f'✏️ Category "<strong>{category.name}</strong>" updated!')
            return redirect('category_list')
    else:
        form = CategoryForm(instance=category)
    return render(request, 'tasks/category_form.html', {
        'form': form,
        'category': category,
        'form_title': 'Edit Category',
        'page_title': 'Edit Category',
    })


@login_required
def category_delete(request, pk):
    """Delete a category."""
    category = get_object_or_404(Category, pk=pk, user=request.user)
    if request.method == 'POST':
        name = category.name
        category.delete()
        messages.success(request, f'🗑️ Category "<strong>{name}</strong>" deleted.')
        return redirect('category_list')
    return render(request, 'tasks/category_confirm_delete.html', {
        'category': category,
        'page_title': 'Delete Category',
    })


# ─────────────────────────────────────────────────────────────────────────────
# EXPORT & PRINT
# ─────────────────────────────────────────────────────────────────────────────

@login_required
def export_tasks_csv(request):
    """Export all tasks to CSV file."""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="tasks_export.csv"'

    writer = csv.writer(response)
    writer.writerow(['Title', 'Description', 'Category', 'Priority', 'Status', 'Due Date', 'Tags', 'Created At'])

    tasks = Task.objects.filter(user=request.user, is_archived=False).select_related('category')
    for task in tasks:
        writer.writerow([
            task.title,
            task.description or '',
            task.category.name if task.category else '',
            task.get_priority_display(),
            task.get_status_display(),
            timezone.localtime(task.due_date).strftime('%Y-%m-%d %H:%M') if task.due_date else '',
            task.tags or '',
            timezone.localtime(task.created_at).strftime('%Y-%m-%d %H:%M'),
        ])

    return response


@login_required
def print_tasks(request):
    """Printable task list view."""
    tasks = Task.objects.filter(user=request.user, is_archived=False).select_related('category')
    return render(request, 'tasks/print_tasks.html', {
        'tasks': tasks,
        'user': request.user,
        'now': timezone.now(),
    })


# ─────────────────────────────────────────────────────────────────────────────
# ERROR HANDLERS
# ─────────────────────────────────────────────────────────────────────────────

def custom_404(request, exception):
    return render(request, '404.html', status=404)


def custom_500(request):
    return render(request, '500.html', status=500)


# ─────────────────────────────────────────────────────────────────────────────
# ADMIN PANEL (staff only)
# ─────────────────────────────────────────────────────────────────────────────

@staff_member_required(login_url='login')
def admin_panel(request):
    """Custom Admin Panel — overview with site-wide statistics."""
    now = timezone.now()
    today = timezone.localtime(now).date()

    # ── User stats
    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()
    staff_users = User.objects.filter(is_staff=True).count()
    new_users_today = User.objects.filter(date_joined__date=today).count()

    # ── Task stats (site-wide)
    all_tasks = Task.objects.all()
    total_tasks = all_tasks.count()
    completed_tasks = all_tasks.filter(status='completed').count()
    pending_tasks = all_tasks.filter(status='pending').count()
    in_progress_tasks = all_tasks.filter(status='in_progress').count()
    overdue_tasks = all_tasks.filter(due_date__lt=now, status__in=['pending', 'in_progress']).count()
    archived_tasks = all_tasks.filter(is_archived=True).count()
    high_priority = all_tasks.filter(priority='high', status__in=['pending', 'in_progress']).count()

    # ── Category stats (site-wide)
    total_categories = Category.objects.count()

    # ── Recent registrations
    recent_users = User.objects.order_by('-date_joined')[:8]

    # ── Top users by task count
    top_users = User.objects.annotate(
        task_count=Count('tasks', filter=Q(tasks__is_archived=False))
    ).order_by('-task_count')[:5]

    # ── Tasks created per day (last 7 days)
    line_labels, line_tasks, line_completed = [], [], []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        line_labels.append(day.strftime('%d %b'))
        line_tasks.append(all_tasks.filter(created_at__date=day).count())
        line_completed.append(all_tasks.filter(updated_at__date=day, status='completed').count())

    chart_data = json.dumps({
        'labels': line_labels,
        'tasks': line_tasks,
        'completed': line_completed,
    })

    # ── System info
    system_info = {
        'python': sys.version.split(' ')[0],
        'django': __import__('django').get_version(),
        'platform': platform.system() + ' ' + platform.release(),
        'db': 'SQLite3',
    }

    context = {
        'page_title': 'Admin Panel',
        'total_users': total_users,
        'active_users': active_users,
        'staff_users': staff_users,
        'new_users_today': new_users_today,
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'pending_tasks': pending_tasks,
        'in_progress_tasks': in_progress_tasks,
        'overdue_tasks': overdue_tasks,
        'archived_tasks': archived_tasks,
        'high_priority': high_priority,
        'total_categories': total_categories,
        'recent_users': recent_users,
        'top_users': top_users,
        'chart_data': chart_data,
        'system_info': system_info,
    }
    return render(request, 'admin_panel/overview.html', context)


@staff_member_required(login_url='login')
def admin_users(request):
    """Admin: Manage all users."""
    query = request.GET.get('q', '').strip()
    filter_type = request.GET.get('filter', 'all')

    users = User.objects.annotate(
        task_count=Count('tasks', filter=Q(tasks__is_archived=False))
    ).order_by('-date_joined')

    if query:
        users = users.filter(
            Q(username__icontains=query) |
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(email__icontains=query)
        )

    if filter_type == 'staff':
        users = users.filter(is_staff=True)
    elif filter_type == 'inactive':
        users = users.filter(is_active=False)
    elif filter_type == 'active':
        users = users.filter(is_active=True, is_staff=False)

    paginator = Paginator(users, 10)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'admin_panel/users.html', {
        'page_title': 'Manage Users',
        'page_obj': page_obj,
        'query': query,
        'filter_type': filter_type,
        'total_users': User.objects.count(),
    })


@staff_member_required(login_url='login')
def admin_user_detail(request, user_id):
    """Admin: View a specific user's details and tasks."""
    target_user = get_object_or_404(User, pk=user_id)
    tasks = Task.objects.filter(user=target_user).select_related('category').order_by('-created_at')

    total = tasks.count()
    completed = tasks.filter(status='completed').count()
    pending = tasks.filter(status='pending').count()
    in_prog = tasks.filter(status='in_progress').count()
    archived = tasks.filter(is_archived=True).count()

    paginator = Paginator(tasks, 10)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'admin_panel/user_detail.html', {
        'page_title': f'User: {target_user.username}',
        'target_user': target_user,
        'page_obj': page_obj,
        'total': total,
        'completed': completed,
        'pending': pending,
        'in_prog': in_prog,
        'archived': archived,
    })


@staff_member_required(login_url='login')
def admin_tasks(request):
    """Admin: View and manage all tasks site-wide."""
    query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '')
    priority_filter = request.GET.get('priority', '')
    user_filter = request.GET.get('user', '')

    tasks = Task.objects.select_related('user', 'category').order_by('-created_at')

    if query:
        tasks = tasks.filter(Q(title__icontains=query) | Q(description__icontains=query))
    if status_filter:
        tasks = tasks.filter(status=status_filter)
    if priority_filter:
        tasks = tasks.filter(priority=priority_filter)
    if user_filter:
        tasks = tasks.filter(user_id=user_filter)

    paginator = Paginator(tasks, 12)
    page_obj = paginator.get_page(request.GET.get('page'))

    all_users = User.objects.filter(tasks__isnull=False).distinct()

    return render(request, 'admin_panel/tasks.html', {
        'page_title': 'All Tasks',
        'page_obj': page_obj,
        'query': query,
        'status_filter': status_filter,
        'priority_filter': priority_filter,
        'user_filter': user_filter,
        'all_users': all_users,
        'total_count': tasks.count(),
    })


@staff_member_required(login_url='login')
def admin_toggle_staff(request, user_id):
    """Admin: Toggle staff status for a user."""
    if request.method == 'POST':
        target = get_object_or_404(User, pk=user_id)
        if target == request.user:
            messages.warning(request, "You cannot change your own staff status.")
        else:
            target.is_staff = not target.is_staff
            target.save()
            status = "granted staff access" if target.is_staff else "revoked staff access"
            messages.success(request, f"Successfully {status} for {target.username}.")
    return redirect('admin_users')


@staff_member_required(login_url='login')
def admin_toggle_active(request, user_id):
    """Admin: Toggle active status (enable/disable) a user account."""
    if request.method == 'POST':
        target = get_object_or_404(User, pk=user_id)
        if target == request.user:
            messages.warning(request, "You cannot deactivate your own account.")
        else:
            target.is_active = not target.is_active
            target.save()
            status = "activated" if target.is_active else "deactivated"
            messages.success(request, f"Account for {target.username} has been {status}.")
    return redirect('admin_users')


@staff_member_required(login_url='login')
def admin_delete_user(request, user_id):
    """Admin: Permanently delete a user account."""
    if request.method == 'POST':
        target = get_object_or_404(User, pk=user_id)
        if target == request.user:
            messages.error(request, "You cannot delete your own account.")
        elif target.is_superuser:
            messages.error(request, "Superuser accounts cannot be deleted from here.")
        else:
            username = target.username
            target.delete()
            messages.success(request, f"User '{username}' and all their data have been deleted.")
    return redirect('admin_users')


@staff_member_required(login_url='login')
def admin_delete_task(request, pk):
    """Admin: Delete any task site-wide."""
    if request.method == 'POST':
        task = get_object_or_404(Task, pk=pk)
        title = task.title
        task.delete()
        messages.success(request, f"Task '{title}' has been deleted.")
    return redirect('admin_tasks')
