<<<<<<< HEAD
# Sports Club Management System
**MCA Minor Project**  
**Technology Stack:** Python, Django 4.2+, MySQL, HTML5, CSS3, Bootstrap 5, JavaScript, Chart.js

---

## 📌 1. Project Overview
The **Sports Club Management System** is a full-stack web application designed for colleges and universities to manage sports disciplines, teams, players, coaching staff, training sessions, daily practice attendance, inter-collegiate tournaments, and athlete performance evaluations.

### Key Roles:
1. **Administrator**: Full administrative control over sports categories, coaches, players, teams, training, tournaments, and performance analytics.
2. **Coach**: Manages assigned teams, creates training drills/schedules, records daily practice attendance with duplicate prevention, evaluates athlete metrics, and views tournaments.
3. **Player (Student Athlete)**: Self-registers, manages personal profile, views assigned team/coach, checks training schedules, views attendance logs, reviews coach performance ratings and feedback.

---

## 🛠️ 2. Technology Stack
- **Backend:** Python, Django Web Framework (MVT Architecture)
- **Database:** MySQL (via Django ORM with `mysqlclient` / `PyMySQL`)
- **Frontend:** HTML5, CSS3, Bootstrap 5.3, Bootstrap Icons, JavaScript
- **Visual Analytics:** Chart.js (Attendance breakdown doughnut chart & team size bar chart)
- **Security:** Django Authentication System, CSRF protection, Role-Based Access Control (RBAC) decorators.

---

## 📁 3. Project Directory Structure
```text
sports_management_system/
│
├── manage.py                          # Django execution CLI
├── requirements.txt                   # Project dependencies
├── db_setup.sql                       # MySQL database DDL schema script
├── README.md                          # Project documentation & execution guide
│
├── sports_management/                 # Root project configuration
│   ├── __init__.py                    # PyMySQL fallback hook
│   ├── settings.py                    # Database, templates, static, apps config
│   ├── urls.py                        # Root URL routing
│   ├── asgi.py                        # ASGI entrypoint
│   └── wsgi.py                        # WSGI entrypoint
│
├── sports/                            # Main application module
│   ├── __init__.py
│   ├── admin.py                       # Django Admin customization & filters
│   ├── apps.py                        # App configuration
│   ├── models.py                      # 8 relational database models
│   ├── views.py                       # Controller views for auth, CRUD, & reports
│   ├── urls.py                        # App URL routes
│   ├── forms.py                       # Bootstrap-styled forms & validations
│   ├── decorators.py                  # RBAC decorators (@admin_required, etc.)
│   ├── context_processors.py          # Injects user role & profile into all templates
│   │
│   ├── management/                    # Custom management commands
│   │   └── commands/
│   │       └── seed_data.py           # Populates realistic demo college sports data
│   │
│   └── migrations/                    # Database migrations
│       └── __init__.py
│
├── static/                            # Static assets
│   ├── css/
│   │   └── custom.css                 # Modern sports dashboard styling & responsive layout
│   └── js/
│       └── main.js                    # Dynamic score calculation & UI helpers
│
└── templates/                         # HTML Templates
    ├── base.html                      # Master base template with Bootstrap 5 CDN
    ├── navbar.html                    # Responsive navigation bar
    ├── sidebar.html                   # Role-specific portal sidebar
    ├── messages.html                  # Bootstrap alert messaging
    │
    └── sports/                        # Module templates
        ├── home.html                  # Landing page with stats & sports showcase
        ├── about.html                 # College sports infrastructure & coaches
        ├── login.html                 # Role-based login with demo credentials
        ├── register.html              # Student athlete self-registration
        ├── profile.html               # Profile view & update
        ├── admin_dashboard.html       # Administrator KPI dashboard
        ├── coach_dashboard.html       # Coach team & training management
        ├── player_dashboard.html      # Athlete schedule, attendance & ratings
        ├── sports_list.html           # Sports categories directory
        ├── sport_form.html            # Add/Edit sport form
        ├── teams_list.html            # Squads directory & filter
        ├── team_detail.html           # Team roster & member enrollment
        ├── team_form.html             # Add/Edit team form
        ├── players_list.html          # Athlete directory & search
        ├── player_form.html           # Add/Edit player form
        ├── coaches_list.html          # Coaching staff directory
        ├── coach_form.html            # Add/Edit coach form
        ├── schedules_list.html        # Practice schedules directory
        ├── schedule_form.html         # Schedule training session form
        ├── attendance_list.html       # Training sessions attendance status
        ├── mark_attendance.html       # Interactive attendance sheet with 0 duplicates
        ├── events_list.html           # Tournaments & meets directory
        ├── event_form.html            # Add/Edit tournament form
        ├── performance_list.html      # Athlete performance ratings directory
        ├── performance_form.html      # Multi-metric evaluation form
        ├── reports.html               # Analytics, charts, & leaderboard
        └── confirm_delete.html        # Safe delete confirmation modal view
```

---

## 🚀 4. Step-by-Step Setup Guide

### Step 1: Open Command Prompt / PowerShell
Open your terminal and navigate to the project directory:
```powershell
cd C:\Users\nikit\MAINPROJECT
```

### Step 2: Create and Activate Python Virtual Environment
```powershell
# Create virtual environment
python -m venv venv

# Activate virtual environment on Windows
.\venv\Scripts\activate
```

### Step 3: Install Required Dependencies
```powershell
pip install -r requirements.txt
```

---

## 🗄️ 5. Database Configuration

### Option A: Using MySQL Database (Standard for Project Submission)
1. Start your MySQL Server (via **XAMPP**, **WAMP**, or native **MySQL Server / Workbench**).
2. Open MySQL CLI or phpMyAdmin and create the database:
   ```sql
   CREATE DATABASE sports_club_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```
3. Verify your database settings in `sports_management/settings.py` (Default matches XAMPP: User `root`, password empty, host `127.0.0.1`, port `3306`).
   You can also pass environment variables if your MySQL has a password:
   ```powershell
   $env:DB_PASSWORD="your_mysql_password"
   ```

### Option B: Quick Testing with SQLite3 (Zero Setup Fallback)
If you want to quickly test the application before starting MySQL:
```powershell
$env:DJANGO_USE_SQLITE="True"
```

---

## ⚙️ 6. Apply Migrations & Seed Sample Data

### Step 1: Create Database Tables via Migrations
```powershell
python manage.py makemigrations
python manage.py migrate
```

### Step 2: Seed Realistic College Sports Demo Data
Run our built-in automated seeder to populate Admin, Coaches, Players, Teams, Practices, Attendance, and Performance:
```powershell
python manage.py seed_data
```

### Step 3: Run the Development Server
```powershell
python manage.py runserver
```
Open your browser and navigate to: **http://127.0.0.1:8000/**

---

## 🔑 7. Default Demo Accounts for Evaluation & Viva

| Role | Username | Password | Access Capabilities |
| :--- | :--- | :--- | :--- |
| **Administrator** | `` | `` | Full system access, all CRUD modules, analytics |
| **Head Coach** | `` | `` | Manage Football squad, training, attendance, rating |
| **Cricket Coach** | `` | `` | Manage Royal Strikers squad & net practices |
| **Student Athlete** | `` | `` | Football striker, personal schedule & attendance |
| **Student Athlete** | ``| `` | Cricket captain, view performance ratings |

---

## 🛡️ 8. Key Functional Highlights for Viva Voce

1. **Role-Based Access Control (RBAC):**  
   Implemented using custom view decorators (`@admin_required`, `@coach_required`, `@player_required` in `sports/decorators.py`). Unauthorized attempts are safely redirected with a warning message.
2. **Duplicate Attendance Prevention:**  
   Enforced at the database model level via `unique_together = ('training_schedule', 'player')` and in views using `Attendance.objects.update_or_create(...)` within an atomic transaction.
3. **Interactive Athlete Scoring:**  
   Coaches assess Physical Fitness, Technical Skill, and Tactical Sense on a 0-10 scale. The overall rating is dynamically calculated client-side in JavaScript and validated by Django models.
4. **Visual Analytics:**  
   Integrated Chart.js on the Reports page rendering an attendance breakdown doughnut chart and team squad bar charts.
=======
# Sports-Managemen-System
>>>>>>> 7bf0c219ca7486a50a0c83ffc8686e8a6c5149fc
