"""
Tasks App URLs — Smart Task Manager
"""

from django.urls import path
from . import views

urlpatterns = [
    # ── Home & Dashboard
    path('', views.home, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),

    # ── Task CRUD
    path('tasks/', views.task_list, name='task_list'),
    path('tasks/create/', views.task_create, name='task_create'),
    path('tasks/<int:pk>/', views.task_detail, name='task_detail'),
    path('tasks/<int:pk>/edit/', views.task_edit, name='task_edit'),
    path('tasks/<int:pk>/delete/', views.task_delete, name='task_delete'),

    # ── AJAX Actions
    path('tasks/<int:pk>/toggle-status/', views.task_toggle_status, name='task_toggle_status'),
    path('tasks/<int:pk>/toggle-favourite/', views.task_toggle_favourite, name='task_toggle_favourite'),
    path('tasks/<int:pk>/archive/', views.task_archive, name='task_archive'),
    path('tasks/<int:pk>/restore/', views.task_restore, name='task_restore'),

    # ── Special Views
    path('tasks/favourites/', views.favourite_tasks, name='favourite_tasks'),
    path('tasks/archived/', views.archived_tasks, name='archived_tasks'),
    path('tasks/today/', views.today_tasks, name='today_tasks'),
    path('tasks/overdue/', views.overdue_tasks_view, name='overdue_tasks'),

    # ── Calendar
    path('calendar/', views.calendar_view, name='calendar'),

    # ── Categories
    path('categories/', views.category_list, name='category_list'),
    path('categories/create/', views.category_create, name='category_create'),
    path('categories/<int:pk>/edit/', views.category_edit, name='category_edit'),
    path('categories/<int:pk>/delete/', views.category_delete, name='category_delete'),

    # ── Export & Print
    path('tasks/export/csv/', views.export_tasks_csv, name='export_csv'),
    path('tasks/print/', views.print_tasks, name='print_tasks'),

    # ── Custom Admin Panel (staff only)
    path('stm-admin/', views.admin_panel, name='admin_panel'),
    path('stm-admin/users/', views.admin_users, name='admin_users'),
    path('stm-admin/users/<int:user_id>/', views.admin_user_detail, name='admin_user_detail'),
    path('stm-admin/tasks/', views.admin_tasks, name='admin_tasks'),
    path('stm-admin/users/<int:user_id>/toggle-staff/', views.admin_toggle_staff, name='admin_toggle_staff'),
    path('stm-admin/users/<int:user_id>/toggle-active/', views.admin_toggle_active, name='admin_toggle_active'),
    path('stm-admin/users/<int:user_id>/delete/', views.admin_delete_user, name='admin_delete_user'),
    path('stm-admin/tasks/<int:pk>/delete/', views.admin_delete_task, name='admin_delete_task'),
]
