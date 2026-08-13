# ⚡ Smart Task Manager (`smart_task_manager`)

> A Final Year Project Level, Portfolio-Ready, Premium SaaS Task Management Web Application built with Python Django, HTML5, CSS3, Bootstrap 5, JavaScript, and Chart.js.

![Smart Task Manager](https://img.shields.io/badge/Django-5.0+-092E20?style=for-the-badge&logo=django&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-ES6+-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![License](https://img.shields.io/badge/License-MIT-blue.style=for-the-badge)

---

## 📌 Project Overview

**Smart Task Manager** is an industry-standard, feature-packed productivity application designed to manage daily workflows, track project milestones, and visualize performance analytics. Built with a modern **Glassmorphism + Gradient UI**, interactive charts, live search, AJAX status toggling, and complete user security.

---

## 🎯 Key Objectives

1. **User Authentication & Isolation:** Multi-tenant architecture where each user accesses exclusively their own tasks and categories.
2. **Interactive Visual Dashboard:** Real-time task statistics with interactive Chart.js visualizations (Pie, Bar, Line charts).
3. **Seamless UX/UI:** SaaS-grade design featuring dark/light mode toggle, smooth animations, glassmorphism cards, micro-interactions, and toast notifications.
4. **Placement Ready Codebase:** Structured following Django best practices (CBVs, forms, modular templates, context processors, and security measures).

---

## ✨ Features Checklist

### 🔐 Authentication & User Management
- [x] User Registration with Email & Name fields
- [x] Login & Logout system
- [x] Change Password & Password Reset (Email-based)
- [x] User Profile management with Avatar image upload, Bio, and Phone number
- [x] Dark / Light Mode preference toggle

### 📋 Task Management (CRUD & Beyond)
- [x] **Create Task:** Title, description, category, priority (High, Medium, Low), due date/time, status, tags
- [x] **Edit Task:** Form with live priority/status badge preview
- [x] **Delete Task:** With confirmation modal
- [x] **View Details:** Countdown timer, completion progress bar, tag list, category badge
- [x] **AJAX Quick Actions:** Instant status toggle (Pending ↔ Completed), Star Favourite, Archive/Restore
- [x] **Search & Filter:** Live debounced search, priority filter, status filter, category filter, multi-attribute sorting
- [x] **Pagination:** 9 tasks per page with responsive page controls
- [x] **Special Views:** Today's Tasks, Overdue Tasks, Favourite Tasks, Archived Tasks
- [x] **Calendar View:** Interactive FullCalendar integration with priority color coding
- [x] **Category Management:** User-defined categories with custom color themes

### 📊 Dashboard & Analytics
- [x] Total Tasks, Completed, Pending, Overdue, Today's Tasks cards
- [x] Counter animation on page load
- [x] Weekly & Monthly progress completion bars
- [x] **Chart.js Visualizations:**
  - 🍩 **Doughnut Chart:** Task Status Distribution
  - 📊 **Bar Chart:** Priority Distribution (High, Medium, Low)
  - 📈 **Line Chart:** Weekly Activity Trend (Created vs Completed)

### 🛠️ Extras & Utilities
- [x] **CSV Export:** One-click download of all user tasks into structured CSV file
- [x] **Print View:** Dedicated clean printable layout with auto-print dialog
- [x] **Toast Notifications:** Floating success/error/warning alerts
- [x] **Loading Spinner & Overlay:** Smooth loading feedback on form submissions
- [x] **Floating Action Button (FAB):** Quick task creation from anywhere
- [x] **Back to Top Button:** Smooth scrolling for long task lists

### 🛡️ Admin Panel & Security
- [x] Customized Django Admin interface with colored badges, search, filters, and fieldsets
- [x] Bulk Admin Actions (Mark Completed, Mark Pending, Archive, Restore)
- [x] Automatic Superuser Creation management command
- [x] Custom 404 & 500 error pages
- [x] CSRF protection and `@login_required` enforcement on all views

---

## 🛠️ Technologies Used

| Layer | Technologies |
| :--- | :--- |
| **Backend** | Python 3.10+, Django 5.x |
| **Database** | SQLite3 (configurable to PostgreSQL/MySQL) |
| **Frontend Framework** | HTML5, CSS3, Bootstrap 5.3 |
| **Icons & Fonts** | Bootstrap Icons 1.11, Google Fonts (Poppins) |
| **Data Visualization** | Chart.js 4.4, FullCalendar 6.1 |
| **Media Handling** | Pillow |

---

## 📁 Project Folder Structure

```
smart_task_manager/
│
├── smart_task_manager/            # Project Configuration
│   ├── settings.py                # App settings, media, static, database
│   ├── urls.py                    # Root URL routing
│   ├── wsgi.py
│   └── asgi.py
│
├── tasks/                         # Main Task App
│   ├── models.py                  # Task & Category models
│   ├── views.py                   # Dashboard, CRUD, AJAX, Export, Print views
│   ├── urls.py                    # Task app URL mappings
│   ├── forms.py                   # TaskForm, CategoryForm, SearchForm
│   ├── admin.py                   # Custom Admin configuration & bulk actions
│   ├── context_processors.py      # Sidebar live counter processor
│   └── management/
│       └── commands/
│           └── create_superuser_if_not_exists.py  # Auto superuser creator
│
├── accounts/                      # User Authentication App
│   ├── models.py                  # User Profile model (Avatar, Bio)
│   ├── views.py                   # Register, Login, Logout, Profile views
│   ├── urls.py                    # Accounts URL routing
│   ├── forms.py                   # Custom auth forms
│   └── admin.py                   # User & Profile admin integration
│
├── templates/                     # HTML Templates
│   ├── base.html                  # Main layout (Sidebar, Navbar, Blobs, Toasts)
│   ├── 404.html                   # Custom 404 error page
│   ├── 500.html                   # Custom 500 error page
│   ├── tasks/                     # Task templates (Dashboard, List, Form, Detail, Calendar, Print)
│   ├── accounts/                  # Auth templates (Login, Register, Profile, Password)
│   └── registration/              # Password reset flow templates
│
├── static/                        # Static Assets
│   ├── css/style.css              # Glassmorphism design system & utility classes
│   ├── js/main.js                 # AJAX handlers, dark mode, toast manager
│   └── images/
│
├── media/                         # User Uploaded Media (Avatars)
├── db.sqlite3                     # SQLite Database
├── manage.py                      # Django CLI Tool
└── README.md                      # Documentation
```

---

## 🚀 Installation & Setup Steps

### Prerequisites
- Python 3.10 or higher installed on your machine
- `pip` package manager

### Step 1: Clone or Navigate to the Workspace
```bash
cd d:\pragna_repose\To_Do_list_app
```

### Step 2: Install Dependencies
```bash
pip install django pillow
```

### Step 3: Run Database Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 4: Create Admin Superuser
Run the automated command:
```bash
python manage.py create_superuser_if_not_exists
```

### Step 5: Start Development Server
```bash
python manage.py runserver
```

Open your browser and navigate to: **`http://127.0.0.1:8000/`**

---

## 🔑 Admin Credentials

| Parameter | Credential |
| :--- | :--- |
| **Admin URL** | `http://127.0.0.1:8000/admin/` |
| **Username** | `admin` |
| **Email** | `admin@example.com` |
| **Password** | `admin123` |

---

## 🖼️ Screenshots Placeholder

> *Add application screenshots here for portfolio presentation*

1. **Dashboard Overview:** Displays stats cards, Chart.js analytics, and recent activity.
2. **Task List & Filters:** Live search bar, category badges, and priority tags.
3. **Calendar View:** FullCalendar grid with color-coded task events.
4. **Dark / Light Mode:** Instant theme switching across all views.

---

## 🔮 Future Enhancements

- 🔔 **Email & Browser Push Notifications:** Reminders before task due date.
- 👥 **Team Task Sharing:** Collaborative tasks with multi-user assignees.
- ⏱️ **Pomodoro Timer:** Embedded pomodoro timer in task detail view.
- 📱 **Mobile App (PWA):** Progressive Web App support for offline usage.

---

## 📄 License

Distributed under the **MIT License**. Free to use for educational, personal, and placement project purposes.