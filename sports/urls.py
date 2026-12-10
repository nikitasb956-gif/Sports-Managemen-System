from django.urls import path
from . import views

urlpatterns = [
    # Public & Auth
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('login/', views.user_login, name='login'),
    path('auth/google/', views.google_login_entry, name='google_login_entry'),
    path('register/', views.user_register, name='register'),
    path('logout/', views.user_logout, name='logout'),
    path('dashboard/', views.dashboard_redirect, name='dashboard_redirect'),
    path('profile/', views.profile_view, name='profile_view'),

    # Role Dashboards
    path('dashboard/admin/', views.admin_dashboard, name='admin_dashboard'),
    path('dashboard/coach/', views.coach_dashboard, name='coach_dashboard'),
    path('dashboard/player/', views.player_dashboard, name='player_dashboard'),

    # Sports CRUD
    path('sports/', views.sports_list, name='sports_list'),
    path('sports/add/', views.sport_create, name='sport_create'),
    path('sports/<int:pk>/edit/', views.sport_update, name='sport_update'),
    path('sports/<int:pk>/delete/', views.sport_delete, name='sport_delete'),

    # Teams CRUD & Memberships
    path('teams/', views.teams_list, name='teams_list'),
    path('teams/<int:pk>/', views.team_detail, name='team_detail'),
    path('teams/add/', views.team_create, name='team_create'),
    path('teams/<int:pk>/edit/', views.team_update, name='team_update'),
    path('teams/<int:pk>/delete/', views.team_delete, name='team_delete'),
    path('teams/<int:team_pk>/add-member/', views.team_add_member, name='team_add_member'),
    path('teams/<int:team_pk>/members/<int:member_pk>/remove/', views.team_remove_member, name='team_remove_member'),

    # Players CRUD
    path('players/', views.players_list, name='players_list'),
    path('players/add/', views.player_create, name='player_create'),
    path('players/<int:pk>/edit/', views.player_update, name='player_update'),
    path('players/<int:pk>/delete/', views.player_delete, name='player_delete'),

    # Coaches CRUD
    path('coaches/', views.coaches_list, name='coaches_list'),
    path('coaches/add/', views.coach_create, name='coach_create'),
    path('coaches/<int:pk>/edit/', views.coach_update, name='coach_update'),
    path('coaches/<int:pk>/delete/', views.coach_delete, name='coach_delete'),

    # Training Schedules CRUD
    path('schedules/', views.schedules_list, name='schedules_list'),
    path('schedules/add/', views.schedule_create, name='schedule_create'),
    path('schedules/<int:pk>/edit/', views.schedule_update, name='schedule_update'),
    path('schedules/<int:pk>/delete/', views.schedule_delete, name='schedule_delete'),

    # Attendance
    path('attendance/', views.attendance_list, name='attendance_list'),
    path('attendance/mark/<int:schedule_pk>/', views.mark_attendance, name='mark_attendance'),

    # Sports Events CRUD
    path('events/', views.events_list, name='events_list'),
    path('events/add/', views.event_create, name='event_create'),
    path('events/<int:pk>/edit/', views.event_update, name='event_update'),
    path('events/<int:pk>/delete/', views.event_delete, name='event_delete'),

    # Performance CRUD
    path('performance/', views.performance_list, name='performance_list'),
    path('performance/add/', views.performance_create, name='performance_create'),
    path('performance/<int:pk>/edit/', views.performance_update, name='performance_update'),
    path('performance/<int:pk>/delete/', views.performance_delete, name='performance_delete'),

    # Reports
    path('reports/', views.reports_view, name='reports_view'),
]
