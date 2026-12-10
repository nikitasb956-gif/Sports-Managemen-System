from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.db.models import Count, Avg, Q
from django.utils import timezone

from .models import (
    UserProfile, Sport, Team, TeamMembership, 
    TrainingSchedule, Attendance, SportsEvent, Performance
)
from .forms import (
    LoginForm, PlayerRegistrationForm, UserProfileUpdateForm,
    CoachManagementForm, PlayerManagementForm, SportForm,
    TeamForm, TeamMembershipForm, TrainingScheduleForm,
    SportsEventForm, PerformanceForm
)
from .decorators import admin_required, coach_required, role_required, get_user_role

# ==========================================
# 1. PUBLIC & AUTHENTICATION VIEWS
# ==========================================

def home(request):
    """Public Landing Page showing key college sports metrics, events, and highlights."""
    stats = {
        'total_sports': Sport.objects.filter(is_active=True).count(),
        'total_teams': Team.objects.count(),
        'total_players': UserProfile.objects.filter(role='PLAYER').count(),
        'total_coaches': UserProfile.objects.filter(role='COACH').count(),
        'total_events': SportsEvent.objects.count(),
    }
    featured_sports = Sport.objects.filter(is_active=True).annotate(team_total=Count('teams'))[:6]
    upcoming_events = SportsEvent.objects.select_related('sport').prefetch_related('participating_teams').order_by('-start_date')[:4]

    context = {
        'stats': stats,
        'featured_sports': featured_sports,
        'upcoming_events': upcoming_events,
    }
    return render(request, 'sports/home.html', context)


def about(request):
    """About College Sports Club & Infrastructure Page."""
    coaches = UserProfile.objects.filter(role='COACH')[:6]
    context = {
        'coaches': coaches,
    }
    return render(request, 'sports/about.html', context)


def _is_google_oauth_configured():
    """Returns True if Google OAuth credentials exist in settings or database SocialApp."""
    google_cfg = getattr(settings, 'SOCIALACCOUNT_PROVIDERS', {}).get('google', {})
    app_cfg = google_cfg.get('APP', {})
    if app_cfg.get('client_id') and app_cfg.get('secret'):
        return True
    try:
        from allauth.socialaccount.models import SocialApp
        return SocialApp.objects.filter(provider='google').exists()
    except Exception:
        return False


def google_login_entry(request):
    """Safely initiates Google OAuth login or informs admin if OAuth keys are not yet configured."""
    if request.user.is_authenticated:
        return redirect('dashboard_redirect')

    if _is_google_oauth_configured():
        return redirect('/accounts/google/login/?process=login')

    messages.warning(
        request,
        "Google Sign-In requires Google OAuth Client ID & Secret. Please sign in with your Username/Email & Password or configure Google SocialApp in Django Admin."
    )
    return redirect('login')


def user_login(request):
    """Handles User Authentication for all roles (supports username or email) with strict authorization check."""
    if request.user.is_authenticated:
        return redirect('dashboard_redirect')

    if request.method == 'POST':
        post_data = request.POST.copy()
        identifier = (post_data.get('username') or '').strip()
        if '@' in identifier:
            matched_user = User.objects.filter(email__iexact=identifier).first()
            if matched_user:
                post_data['username'] = matched_user.username

        form = LoginForm(request, data=post_data)
        if form.is_valid():
            user = form.get_user()

            # Check if user has an authorized profile created by Admin
            user_role = None
            if user.is_superuser or user.is_staff:
                user_role = 'ADMIN'
            elif hasattr(user, 'userprofile'):
                profile = user.userprofile
                if profile and profile.role in ['ADMIN', 'COACH', 'PLAYER']:
                    user_role = profile.role

            if not user_role:
                messages.error(
                    request,
                    "Access Denied: Only accounts created and assigned by the Administrator are authorized to log in."
                )
                return render(request, 'sports/login.html', {
                    'form': form,
                    'google_configured': _is_google_oauth_configured(),
                })

            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            role_label = dict(UserProfile.ROLE_CHOICES).get(user_role, user_role)
            messages.success(request, f"Welcome back, {user.first_name or user.username} ({role_label})!")
            return redirect('dashboard_redirect')
        else:
            messages.error(request, "Invalid username/email or password. Please verify credentials.")
    else:
        form = LoginForm()

    return render(request, 'sports/login.html', {
        'form': form,
        'google_configured': _is_google_oauth_configured(),
    })


def user_register(request):
    """
    Public registration is restricted because Admin creates and manages all Coach and Player accounts.
    Redirects to login with informative notification.
    """
    messages.info(
        request, 
        "Player and Coach accounts are created directly by the Sports Administrator. Please log in with your assigned credentials."
    )
    return redirect('login')


@login_required
def user_logout(request):
    """Logs out user and redirects to home."""
    logout(request)
    messages.info(request, "You have been logged out successfully.")
    return redirect('home')


@login_required
def dashboard_redirect(request):
    """Directs authenticated user to their role-specific dashboard."""
    role = get_user_role(request.user)
    if role == 'ADMIN':
        return redirect('admin_dashboard')
    elif role == 'COACH':
        return redirect('coach_dashboard')
    else:
        return redirect('player_dashboard')


@login_required
def profile_view(request):
    """Allows any logged-in user to view and update their profile details."""
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        form = UserProfileUpdateForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile has been updated successfully!")
            return redirect('profile_view')
        else:
            messages.error(request, "Please correct the form errors.")
    else:
        form = UserProfileUpdateForm(instance=profile)

    return render(request, 'sports/profile.html', {'form': form, 'profile': profile})


# ==========================================
# 2. ROLE DASHBOARD VIEWS
# ==========================================

@admin_required
def admin_dashboard(request):
    """Administrator Overview Dashboard with KPI stats, real DB charts, and recent activity."""
    total_players = UserProfile.objects.filter(role='PLAYER').count()
    total_coaches = UserProfile.objects.filter(role='COACH').count()
    total_teams = Team.objects.count()
    total_sports = Sport.objects.count()
    total_events = SportsEvent.objects.count()
    total_schedules = TrainingSchedule.objects.count()

    recent_schedules = TrainingSchedule.objects.select_related('team', 'team__sport').order_by('-date', '-start_time')[:6]
    upcoming_events = SportsEvent.objects.select_related('sport').order_by('-start_date')[:5]
    recent_performances = Performance.objects.select_related('player__user', 'player', 'assessed_by').order_by('-assessment_date')[:6]

    # Real DB analytics data for Admin Dashboard charts
    teams_with_counts = Team.objects.annotate(players_count=Count('memberships')).select_related('sport')
    sports_with_counts = Sport.objects.annotate(teams_count=Count('teams')).order_by('-teams_count')

    present_count = Attendance.objects.filter(status='PRESENT').count()
    absent_count = Attendance.objects.filter(status='ABSENT').count()
    late_count = Attendance.objects.filter(status='LATE').count()
    excused_count = Attendance.objects.filter(status='EXCUSED').count()
    total_attendances = present_count + absent_count + late_count + excused_count
    attendance_rate = round((present_count / total_attendances * 100), 1) if total_attendances > 0 else 0

    context = {
        'total_players': total_players,
        'total_coaches': total_coaches,
        'total_teams': total_teams,
        'total_sports': total_sports,
        'total_events': total_events,
        'total_schedules': total_schedules,
        'recent_schedules': recent_schedules,
        'upcoming_events': upcoming_events,
        'recent_performances': recent_performances,
        'teams_with_counts': teams_with_counts,
        'sports_with_counts': sports_with_counts,
        'present_count': present_count,
        'absent_count': absent_count,
        'late_count': late_count,
        'excused_count': excused_count,
        'total_attendances': total_attendances,
        'attendance_rate': attendance_rate,
    }
    return render(request, 'sports/admin_dashboard.html', context)


@coach_required
def coach_dashboard(request):
    """Coach Overview Dashboard showing assigned teams, players, sports info, and events."""
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    assigned_teams = Team.objects.filter(coach=profile).select_related('sport').prefetch_related('memberships__player__user')

    # If admin accesses coach dashboard, show all teams
    if profile.role == 'ADMIN' or request.user.is_superuser:
        assigned_teams = Team.objects.all().select_related('sport').prefetch_related('memberships__player__user')

    team_ids = assigned_teams.values_list('id', flat=True)
    sport_ids = assigned_teams.values_list('sport_id', flat=True).distinct()

    team_memberships = TeamMembership.objects.filter(team_id__in=team_ids).select_related('player__user', 'team', 'team__sport')
    assigned_players_count = team_memberships.values('player').distinct().count()

    assigned_sports = Sport.objects.filter(id__in=sport_ids).distinct()
    upcoming_schedules = TrainingSchedule.objects.filter(
        team_id__in=team_ids
    ).select_related('team', 'team__sport').order_by('-date', '-start_time')[:6]

    coach_events = SportsEvent.objects.filter(
        Q(sport_id__in=sport_ids) | Q(participating_teams__id__in=team_ids)
    ).select_related('sport').distinct().order_by('-start_date')[:5]

    recent_evaluations = Performance.objects.filter(
        assessed_by=request.user
    ).select_related('player__user').order_by('-assessment_date')[:5]

    context = {
        'profile': profile,
        'assigned_teams': assigned_teams,
        'assigned_players_count': assigned_players_count,
        'team_memberships': team_memberships,
        'assigned_sports': assigned_sports,
        'upcoming_schedules': upcoming_schedules,
        'coach_events': coach_events,
        'recent_evaluations': recent_evaluations,
    }
    return render(request, 'sports/coach_dashboard.html', context)


@login_required
def player_dashboard(request):
    """Player Dashboard showing personal profile, team/sports info, upcoming events, attendance, and ratings."""
    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    memberships = TeamMembership.objects.filter(player=profile).select_related('team__sport', 'team__coach__user')
    my_teams = [m.team for m in memberships]
    my_sport_ids = [m.team.sport_id for m in memberships]

    # Schedules for teams the player is a member of
    upcoming_schedules = TrainingSchedule.objects.filter(
        team__in=my_teams
    ).select_related('team', 'team__sport').order_by('-date', '-start_time')[:6]

    # Events relevant to player's teams/sports (or general upcoming events)
    upcoming_events = SportsEvent.objects.filter(
        Q(participating_teams__in=my_teams) | Q(sport_id__in=my_sport_ids)
    ).select_related('sport').distinct().order_by('-start_date')[:5]
    if not upcoming_events.exists():
        upcoming_events = SportsEvent.objects.select_related('sport').order_by('-start_date')[:4]

    # Attendance records
    attendance_records = Attendance.objects.filter(player=profile).select_related('training_schedule__team').order_by('-training_schedule__date')[:6]
    total_sessions = Attendance.objects.filter(player=profile).count()
    present_sessions = Attendance.objects.filter(player=profile, status='PRESENT').count()
    attendance_rate = round((present_sessions / total_sessions * 100), 1) if total_sessions > 0 else 0

    # Performance evaluations
    performances = Performance.objects.filter(player=profile).select_related('assessed_by').order_by('-assessment_date')[:5]
    avg_rating = performances.aggregate(Avg('overall_rating'))['overall_rating__avg']
    avg_rating = round(avg_rating, 1) if avg_rating else 0.0

    context = {
        'profile': profile,
        'memberships': memberships,
        'upcoming_schedules': upcoming_schedules,
        'upcoming_events': upcoming_events,
        'attendance_records': attendance_records,
        'total_sessions': total_sessions,
        'present_sessions': present_sessions,
        'attendance_rate': attendance_rate,
        'performances': performances,
        'avg_rating': avg_rating,
    }
    return render(request, 'sports/player_dashboard.html', context)


# ==========================================
# 3. SPORTS CATEGORY MANAGEMENT (CRUD)
# ==========================================

@login_required
def sports_list(request):
    """List all sports with search & category filtering."""
    query = request.GET.get('q', '').strip()
    category = request.GET.get('category', '').strip()

    sports = Sport.objects.all()
    if query:
        sports = sports.filter(Q(name__icontains=query) | Q(description__icontains=query))
    if category:
        sports = sports.filter(category_type=category)

    return render(request, 'sports/sports_list.html', {
        'sports': sports,
        'query': query,
        'category': category
    })


@admin_required
def sport_create(request):
    """Create a new sport category."""
    if request.method == 'POST':
        form = SportForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Sport added successfully!")
            return redirect('sports_list')
    else:
        form = SportForm()
    return render(request, 'sports/sport_form.html', {'form': form, 'title': 'Add New Sport'})


@admin_required
def sport_update(request, pk):
    """Edit an existing sport."""
    sport = get_object_or_404(Sport, pk=pk)
    if request.method == 'POST':
        form = SportForm(request.POST, instance=sport)
        if form.is_valid():
            form.save()
            messages.success(request, "Sport updated successfully!")
            return redirect('sports_list')
    else:
        form = SportForm(instance=sport)
    return render(request, 'sports/sport_form.html', {'form': form, 'title': f'Edit Sport: {sport.name}'})


@admin_required
def sport_delete(request, pk):
    """Delete a sport."""
    sport = get_object_or_404(Sport, pk=pk)
    if request.method == 'POST':
        sport_name = sport.name
        sport.delete()
        messages.success(request, f"Sport '{sport_name}' removed.")
        return redirect('sports_list')
    return render(request, 'sports/confirm_delete.html', {
        'item': sport, 
        'item_type': 'Sport', 
        'cancel_url': 'sports_list'
    })


# ==========================================
# 4. TEAM MANAGEMENT MODULE (CRUD)
# ==========================================

@login_required
def teams_list(request):
    """List all teams with search and sport filter."""
    query = request.GET.get('q', '').strip()
    sport_id = request.GET.get('sport', '').strip()

    teams = Team.objects.select_related('sport', 'coach__user').prefetch_related('memberships')
    if query:
        teams = teams.filter(Q(name__icontains=query) | Q(coach__user__first_name__icontains=query))
    if sport_id:
        teams = teams.filter(sport_id=sport_id)

    sports = Sport.objects.filter(is_active=True)
    return render(request, 'sports/teams_list.html', {
        'teams': teams,
        'sports': sports,
        'query': query,
        'selected_sport': sport_id
    })


@login_required
def team_detail(request, pk):
    """View team roster, coach, schedules, and manage team members."""
    team = get_object_or_404(Team.objects.select_related('sport', 'coach__user'), pk=pk)
    memberships = team.memberships.select_related('player__user').order_by('-is_captain', 'jersey_number')
    schedules = team.training_schedules.order_by('-date')[:5]

    # Available players not already in this team
    existing_player_ids = memberships.values_list('player_id', flat=True)
    available_players = UserProfile.objects.filter(role='PLAYER').exclude(id__in=existing_player_ids)

    form = TeamMembershipForm(initial={'team': team})

    return render(request, 'sports/team_detail.html', {
        'team': team,
        'memberships': memberships,
        'schedules': schedules,
        'available_players': available_players,
        'form': form,
    })


@admin_required
def team_create(request):
    """Create a new Team and assign a Coach."""
    if request.method == 'POST':
        form = TeamForm(request.POST)
        if form.is_valid():
            team = form.save()
            messages.success(request, f"Team '{team.name}' created successfully!")
            return redirect('team_detail', pk=team.pk)
    else:
        form = TeamForm()
    return render(request, 'sports/team_form.html', {'form': form, 'title': 'Create New Team'})


@admin_required
def team_update(request, pk):
    """Update Team Details."""
    team = get_object_or_404(Team, pk=pk)
    if request.method == 'POST':
        form = TeamForm(request.POST, instance=team)
        if form.is_valid():
            form.save()
            messages.success(request, f"Team '{team.name}' updated successfully!")
            return redirect('team_detail', pk=team.pk)
    else:
        form = TeamForm(instance=team)
    return render(request, 'sports/team_form.html', {'form': form, 'title': f'Edit Team: {team.name}'})


@admin_required
def team_delete(request, pk):
    """Delete a Team."""
    team = get_object_or_404(Team, pk=pk)
    if request.method == 'POST':
        team_name = team.name
        team.delete()
        messages.success(request, f"Team '{team_name}' removed.")
        return redirect('teams_list')
    return render(request, 'sports/confirm_delete.html', {
        'item': team,
        'item_type': 'Team',
        'cancel_url': 'teams_list'
    })


@coach_required
def team_add_member(request, team_pk):
    """Assign a player to a team."""
    team = get_object_or_404(Team, pk=team_pk)
    if request.method == 'POST':
        player_id = request.POST.get('player_id')
        jersey_number = request.POST.get('jersey_number') or None
        position = request.POST.get('position', '').strip()
        is_captain = bool(request.POST.get('is_captain'))

        player = get_object_or_404(UserProfile, pk=player_id, role='PLAYER')
        
        # Check duplicate
        if TeamMembership.objects.filter(team=team, player=player).exists():
            messages.warning(request, f"{player.user.get_full_name()} is already a member of this team.")
        else:
            TeamMembership.objects.create(
                team=team,
                player=player,
                jersey_number=jersey_number,
                position=position,
                is_captain=is_captain
            )
            messages.success(request, f"{player.user.get_full_name() or player.user.username} joined {team.name}!")
            
    return redirect('team_detail', pk=team.pk)


@coach_required
def team_remove_member(request, team_pk, member_pk):
    """Remove a player from a team."""
    team = get_object_or_404(Team, pk=team_pk)
    membership = get_object_or_404(TeamMembership, pk=member_pk, team=team)
    if request.method == 'POST':
        player_name = membership.player.user.get_full_name() or membership.player.user.username
        membership.delete()
        messages.success(request, f"{player_name} removed from {team.name}.")
    return redirect('team_detail', pk=team.pk)


# ==========================================
# 5. PLAYER MANAGEMENT MODULE (Admin)
# ==========================================

@login_required
def players_list(request):
    """List players with search by name, position, or phone."""
    query = request.GET.get('q', '').strip()
    players = UserProfile.objects.filter(role='PLAYER').select_related('user').prefetch_related('team_memberships__team')

    if query:
        players = players.filter(
            Q(user__first_name__icontains=query) |
            Q(user__last_name__icontains=query) |
            Q(user__username__icontains=query) |
            Q(specialization_or_position__icontains=query) |
            Q(phone__icontains=query)
        )

    return render(request, 'sports/players_list.html', {
        'players': players,
        'query': query
    })


@admin_required
def player_create(request):
    """Admin adds a new Player manually."""
    if request.method == 'POST':
        form = PlayerManagementForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                with transaction.atomic():
                    username = form.cleaned_data['username']
                    password = form.cleaned_data.get('password') or 'player123'
                    
                    if User.objects.filter(username=username).exists():
                        messages.error(request, "A user with this username already exists.")
                        return render(request, 'sports/player_form.html', {'form': form, 'title': 'Add New Player'})

                    user = User.objects.create_user(
                        username=username,
                        email=form.cleaned_data['email'],
                        password=password,
                        first_name=form.cleaned_data['first_name'],
                        last_name=form.cleaned_data['last_name']
                    )
                    profile = form.save(commit=False)
                    profile.user = user
                    profile.role = 'PLAYER'
                    profile.save()
                    messages.success(request, f"Player {user.get_full_name() or user.username} registered successfully!")
                    return redirect('players_list')
            except Exception as e:
                messages.error(request, f"Error creating player: {str(e)}")
    else:
        form = PlayerManagementForm()
        
    return render(request, 'sports/player_form.html', {'form': form, 'title': 'Add New Player'})


@admin_required
def player_update(request, pk):
    """Admin updates Player details."""
    profile = get_object_or_404(UserProfile, pk=pk, role='PLAYER')
    if request.method == 'POST':
        form = PlayerManagementForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            try:
                with transaction.atomic():
                    user = profile.user
                    user.first_name = form.cleaned_data['first_name']
                    user.last_name = form.cleaned_data['last_name']
                    user.email = form.cleaned_data['email']
                    if form.cleaned_data.get('password'):
                        user.set_password(form.cleaned_data['password'])
                    user.save()
                    form.save()
                    messages.success(request, f"Player {user.get_full_name() or user.username} updated.")
                    return redirect('players_list')
            except Exception as e:
                messages.error(request, f"Error updating player: {str(e)}")
    else:
        initial_data = {
            'username': profile.user.username,
            'first_name': profile.user.first_name,
            'last_name': profile.user.last_name,
            'email': profile.user.email,
        }
        form = PlayerManagementForm(instance=profile, initial=initial_data)

    return render(request, 'sports/player_form.html', {'form': form, 'title': f'Edit Player: {profile.user.username}'})


@admin_required
def player_delete(request, pk):
    """Admin deletes a Player."""
    profile = get_object_or_404(UserProfile, pk=pk, role='PLAYER')
    if request.method == 'POST':
        user = profile.user
        user_name = user.get_full_name() or user.username
        user.delete() # Casacades to UserProfile
        messages.success(request, f"Player '{user_name}' deleted.")
        return redirect('players_list')
    return render(request, 'sports/confirm_delete.html', {
        'item': profile.user.get_full_name() or profile.user.username,
        'item_type': 'Player',
        'cancel_url': 'players_list'
    })


# ==========================================
# 6. COACH MANAGEMENT MODULE (Admin)
# ==========================================

@login_required
def coaches_list(request):
    """List all Coaches with their coached teams."""
    coaches = UserProfile.objects.filter(role='COACH').select_related('user').prefetch_related('coached_teams')
    return render(request, 'sports/coaches_list.html', {'coaches': coaches})


@admin_required
def coach_create(request):
    """Admin adds a new Coach."""
    if request.method == 'POST':
        form = CoachManagementForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                with transaction.atomic():
                    username = form.cleaned_data['username']
                    password = form.cleaned_data.get('password') or 'coach123'
                    
                    if User.objects.filter(username=username).exists():
                        messages.error(request, "A user with this username already exists.")
                        return render(request, 'sports/coach_form.html', {'form': form, 'title': 'Add New Coach'})

                    user = User.objects.create_user(
                        username=username,
                        email=form.cleaned_data['email'],
                        password=password,
                        first_name=form.cleaned_data['first_name'],
                        last_name=form.cleaned_data['last_name']
                    )
                    profile = form.save(commit=False)
                    profile.user = user
                    profile.role = 'COACH'
                    profile.save()
                    messages.success(request, f"Coach {user.get_full_name() or user.username} added successfully!")
                    return redirect('coaches_list')
            except Exception as e:
                messages.error(request, f"Error adding coach: {str(e)}")
    else:
        form = CoachManagementForm()

    return render(request, 'sports/coach_form.html', {'form': form, 'title': 'Add New Coach'})


@admin_required
def coach_update(request, pk):
    """Admin updates Coach information."""
    profile = get_object_or_404(UserProfile, pk=pk, role='COACH')
    if request.method == 'POST':
        form = CoachManagementForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            try:
                with transaction.atomic():
                    user = profile.user
                    user.first_name = form.cleaned_data['first_name']
                    user.last_name = form.cleaned_data['last_name']
                    user.email = form.cleaned_data['email']
                    if form.cleaned_data.get('password'):
                        user.set_password(form.cleaned_data['password'])
                    user.save()
                    form.save()
                    messages.success(request, f"Coach {user.get_full_name() or user.username} updated.")
                    return redirect('coaches_list')
            except Exception as e:
                messages.error(request, f"Error updating coach: {str(e)}")
    else:
        initial_data = {
            'username': profile.user.username,
            'first_name': profile.user.first_name,
            'last_name': profile.user.last_name,
            'email': profile.user.email,
        }
        form = CoachManagementForm(instance=profile, initial=initial_data)

    return render(request, 'sports/coach_form.html', {'form': form, 'title': f'Edit Coach: {profile.user.username}'})


@admin_required
def coach_delete(request, pk):
    """Admin deletes a Coach."""
    profile = get_object_or_404(UserProfile, pk=pk, role='COACH')
    if request.method == 'POST':
        user = profile.user
        user_name = user.get_full_name() or user.username
        user.delete()
        messages.success(request, f"Coach '{user_name}' deleted.")
        return redirect('coaches_list')
    return render(request, 'sports/confirm_delete.html', {
        'item': profile.user.get_full_name() or profile.user.username,
        'item_type': 'Coach',
        'cancel_url': 'coaches_list'
    })


# ==========================================
# 7. TRAINING SCHEDULE MODULE (CRUD)
# ==========================================

@login_required
def schedules_list(request):
    """List training sessions with date & team filters."""
    query_team = request.GET.get('team', '')
    query_status = request.GET.get('status', '')

    schedules = TrainingSchedule.objects.select_related('team__sport').all()
    if query_team:
        schedules = schedules.filter(team_id=query_team)
    if query_status:
        schedules = schedules.filter(status=query_status)

    teams = Team.objects.all()
    return render(request, 'sports/schedules_list.html', {
        'schedules': schedules,
        'teams': teams,
        'selected_team': query_team,
        'selected_status': query_status
    })


@coach_required
def schedule_create(request):
    """Create a new training session."""
    if request.method == 'POST':
        form = TrainingScheduleForm(request.POST)
        if form.is_valid():
            schedule = form.save(commit=False)
            schedule.created_by = request.user
            schedule.save()
            messages.success(request, f"Training session '{schedule.title}' scheduled successfully!")
            return redirect('schedules_list')
    else:
        form = TrainingScheduleForm()
    return render(request, 'sports/schedule_form.html', {'form': form, 'title': 'Create Training Schedule'})


@coach_required
def schedule_update(request, pk):
    """Update an existing training session."""
    schedule = get_object_or_404(TrainingSchedule, pk=pk)
    if request.method == 'POST':
        form = TrainingScheduleForm(request.POST, instance=schedule)
        if form.is_valid():
            form.save()
            messages.success(request, "Training schedule updated!")
            return redirect('schedules_list')
    else:
        form = TrainingScheduleForm(instance=schedule)
    return render(request, 'sports/schedule_form.html', {'form': form, 'title': f'Edit Schedule: {schedule.title}'})


@coach_required
def schedule_delete(request, pk):
    """Delete a training session."""
    schedule = get_object_or_404(TrainingSchedule, pk=pk)
    if request.method == 'POST':
        title = schedule.title
        schedule.delete()
        messages.success(request, f"Schedule '{title}' removed.")
        return redirect('schedules_list')
    return render(request, 'sports/confirm_delete.html', {
        'item': schedule.title,
        'item_type': 'Training Schedule',
        'cancel_url': 'schedules_list'
    })


# ==========================================
# 8. ATTENDANCE MANAGEMENT MODULE
# ==========================================

@coach_required
def attendance_list(request):
    """Overview of training sessions and attendance completion stats."""
    schedules = TrainingSchedule.objects.select_related('team').annotate(
        attendees_count=Count('attendances')
    ).order_by('-date', '-start_time')

    return render(request, 'sports/attendance_list.html', {
        'schedules': schedules,
    })


@coach_required
def mark_attendance(request, schedule_pk):
    """
    Mark or update attendance for all players in the team of this training session.
    Strictly prevents duplicate attendance records using get_or_create or update_or_create.
    """
    schedule = get_object_or_404(
        TrainingSchedule.objects.select_related('team__sport'), 
        pk=schedule_pk
    )
    memberships = schedule.team.memberships.select_related('player__user').order_by('player__user__first_name')
    
    # Existing attendance map: {player_id: Attendance instance}
    existing_attendance = {
        att.player_id: att for att in Attendance.objects.filter(training_schedule=schedule)
    }

    if request.method == 'POST':
        try:
            with transaction.atomic():
                for membership in memberships:
                    player = membership.player
                    status_key = f"status_{player.id}"
                    remarks_key = f"remarks_{player.id}"
                    
                    status = request.POST.get(status_key, 'PRESENT')
                    remarks = request.POST.get(remarks_key, '')

                    # update_or_create prevents duplicate entries for the same player & session
                    Attendance.objects.update_or_create(
                        training_schedule=schedule,
                        player=player,
                        defaults={
                            'status': status,
                            'remarks': remarks,
                            'marked_by': request.user,
                        }
                    )
                # Auto update schedule status to COMPLETED if it was SCHEDULED
                if schedule.status == 'SCHEDULED':
                    schedule.status = 'COMPLETED'
                    schedule.save()

                messages.success(request, f"Attendance for {schedule.title} recorded successfully!")
                return redirect('attendance_list')
        except Exception as e:
            messages.error(request, f"Failed to record attendance: {str(e)}")

    # Prepare roster for template with current marked values
    roster_data = []
    for m in memberships:
        att = existing_attendance.get(m.player_id)
        roster_data.append({
            'player': m.player,
            'jersey_number': m.jersey_number,
            'position': m.position,
            'current_status': att.status if att else 'PRESENT',
            'current_remarks': att.remarks if att else '',
        })

    return render(request, 'sports/mark_attendance.html', {
        'schedule': schedule,
        'roster_data': roster_data,
        'status_choices': Attendance.STATUS_CHOICES,
    })


# ==========================================
# 9. SPORTS EVENT MANAGEMENT MODULE (CRUD)
# ==========================================

@login_required
def events_list(request):
    """List tournaments, meets, and matches with status filter."""
    status_filter = request.GET.get('status', '')
    events = SportsEvent.objects.select_related('sport').prefetch_related('participating_teams').all()

    if status_filter:
        events = events.filter(status=status_filter)

    return render(request, 'sports/events_list.html', {
        'events': events,
        'selected_status': status_filter,
    })


@coach_required
def event_create(request):
    """Create a new sports tournament / event."""
    if request.method == 'POST':
        form = SportsEventForm(request.POST)
        if form.is_valid():
            event = form.save()
            messages.success(request, f"Sports event '{event.title}' created successfully!")
            return redirect('events_list')
    else:
        form = SportsEventForm()
    return render(request, 'sports/event_form.html', {'form': form, 'title': 'Create Sports Event'})


@coach_required
def event_update(request, pk):
    """Update an existing sports event."""
    event = get_object_or_404(SportsEvent, pk=pk)
    if request.method == 'POST':
        form = SportsEventForm(request.POST, instance=event)
        if form.is_valid():
            form.save()
            messages.success(request, f"Sports event '{event.title}' updated successfully!")
            return redirect('events_list')
    else:
        form = SportsEventForm(instance=event)
    return render(request, 'sports/event_form.html', {'form': form, 'title': f'Edit Event: {event.title}'})


@admin_required
def event_delete(request, pk):
    """Delete a sports event."""
    event = get_object_or_404(SportsEvent, pk=pk)
    if request.method == 'POST':
        title = event.title
        event.delete()
        messages.success(request, f"Event '{title}' removed.")
        return redirect('events_list')
    return render(request, 'sports/confirm_delete.html', {
        'item': event.title,
        'item_type': 'Sports Event',
        'cancel_url': 'events_list'
    })


# ==========================================
# 10. PLAYER PERFORMANCE MODULE (CRUD)
# ==========================================

@login_required
def performance_list(request):
    """List performance ratings and assessments."""
    query = request.GET.get('q', '').strip()
    performances = Performance.objects.select_related(
        'player__user', 'training_schedule', 'event', 'assessed_by'
    ).all()

    if query:
        performances = performances.filter(
            Q(player__user__first_name__icontains=query) |
            Q(player__user__last_name__icontains=query) |
            Q(player__user__username__icontains=query)
        )

    # Calculate average overall rating across all records
    avg_score = performances.aggregate(Avg('overall_rating'))['overall_rating__avg']
    avg_score = round(avg_score, 1) if avg_score else 0.0

    return render(request, 'sports/performance_list.html', {
        'performances': performances,
        'avg_score': avg_score,
        'query': query,
    })


@coach_required
def performance_create(request):
    """Record a new player performance evaluation."""
    if request.method == 'POST':
        form = PerformanceForm(request.POST)
        if form.is_valid():
            evaluation = form.save(commit=False)
            evaluation.assessed_by = request.user
            evaluation.save()
            messages.success(request, f"Performance rating for {evaluation.player} saved!")
            return redirect('performance_list')
    else:
        player_id = request.GET.get('player')
        initial_data = {}
        if player_id:
            initial_data['player'] = player_id
        form = PerformanceForm(initial=initial_data)

    return render(request, 'sports/performance_form.html', {'form': form, 'title': 'Evaluate Player Performance'})


@coach_required
def performance_update(request, pk):
    """Update an existing performance assessment."""
    evaluation = get_object_or_404(Performance, pk=pk)
    if request.method == 'POST':
        form = PerformanceForm(request.POST, instance=evaluation)
        if form.is_valid():
            form.save()
            messages.success(request, "Performance record updated successfully!")
            return redirect('performance_list')
    else:
        form = PerformanceForm(instance=evaluation)
    return render(request, 'sports/performance_form.html', {'form': form, 'title': f'Edit Rating: {evaluation.player}'})


@coach_required
def performance_delete(request, pk):
    """Delete a performance record."""
    evaluation = get_object_or_404(Performance, pk=pk)
    if request.method == 'POST':
        evaluation.delete()
        messages.success(request, "Performance record deleted.")
        return redirect('performance_list')
    return render(request, 'sports/confirm_delete.html', {
        'item': f"Rating for {evaluation.player} ({evaluation.assessment_date})",
        'item_type': 'Performance Record',
        'cancel_url': 'performance_list'
    })


# ==========================================
# 11. REPORTS & ANALYTICS MODULE
# ==========================================

@coach_required
def reports_view(request):
    """Comprehensive analytics and report generation dashboard."""
    # 1. Total KPI counters
    total_players = UserProfile.objects.filter(role='PLAYER').count()
    total_coaches = UserProfile.objects.filter(role='COACH').count()
    total_teams = Team.objects.count()
    total_sports = Sport.objects.count()
    total_events = SportsEvent.objects.count()
    total_schedules = TrainingSchedule.objects.count()

    # 2. Overall attendance breakdown
    total_attendances = Attendance.objects.count()
    present_count = Attendance.objects.filter(status='PRESENT').count()
    absent_count = Attendance.objects.filter(status='ABSENT').count()
    late_count = Attendance.objects.filter(status='LATE').count()
    excused_count = Attendance.objects.filter(status='EXCUSED').count()

    overall_attendance_rate = round((present_count / total_attendances * 100), 1) if total_attendances > 0 else 0

    # 3. Top performers by overall rating
    top_performers = Performance.objects.select_related('player__user').order_by('-overall_rating')[:5]

    # 4. Team distribution
    teams_with_counts = Team.objects.annotate(players_count=Count('memberships')).select_related('sport', 'coach__user')

    context = {
        'total_players': total_players,
        'total_coaches': total_coaches,
        'total_teams': total_teams,
        'total_sports': total_sports,
        'total_events': total_events,
        'total_schedules': total_schedules,
        'total_attendances': total_attendances,
        'present_count': present_count,
        'absent_count': absent_count,
        'late_count': late_count,
        'excused_count': excused_count,
        'overall_attendance_rate': overall_attendance_rate,
        'top_performers': top_performers,
        'teams_with_counts': teams_with_counts,
    }
    return render(request, 'sports/reports.html', context)
