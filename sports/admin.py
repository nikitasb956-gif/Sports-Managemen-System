from django.contrib import admin
from .models import (
    UserProfile, Sport, Team, TeamMembership,
    TrainingSchedule, Attendance, SportsEvent, Performance
)

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'phone', 'gender', 'specialization_or_position', 'created_at')
    list_filter = ('role', 'gender')
    search_fields = ('user__username', 'user__first_name', 'user__last_name', 'phone', 'specialization_or_position')


@admin.register(Sport)
class SportAdmin(admin.ModelAdmin):
    list_display = ('name', 'category_type', 'max_team_members', 'is_active', 'created_at')
    list_filter = ('category_type', 'is_active')
    search_fields = ('name', 'description')


class TeamMembershipInline(admin.TabularInline):
    model = TeamMembership
    extra = 1


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ('name', 'sport', 'coach', 'member_count', 'created_at')
    list_filter = ('sport',)
    search_fields = ('name', 'coach__user__first_name', 'coach__user__last_name')
    inlines = [TeamMembershipInline]


@admin.register(TeamMembership)
class TeamMembershipAdmin(admin.ModelAdmin):
    list_display = ('player', 'team', 'jersey_number', 'position', 'is_captain', 'joined_at')
    list_filter = ('team', 'is_captain')
    search_fields = ('player__user__first_name', 'player__user__last_name', 'team__name')


@admin.register(TrainingSchedule)
class TrainingScheduleAdmin(admin.ModelAdmin):
    list_display = ('title', 'team', 'date', 'start_time', 'end_time', 'venue_or_ground', 'status')
    list_filter = ('status', 'date', 'team')
    search_fields = ('title', 'venue_or_ground', 'team__name')


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('player', 'training_schedule', 'status', 'marked_at', 'marked_by')
    list_filter = ('status', 'training_schedule__team', 'training_schedule__date')
    search_fields = ('player__user__first_name', 'player__user__last_name', 'training_schedule__title')


@admin.register(SportsEvent)
class SportsEventAdmin(admin.ModelAdmin):
    list_display = ('title', 'sport', 'event_type', 'start_date', 'end_date', 'status', 'venue')
    list_filter = ('event_type', 'status', 'sport')
    search_fields = ('title', 'venue', 'organized_by')
    filter_horizontal = ('participating_teams',)


@admin.register(Performance)
class PerformanceAdmin(admin.ModelAdmin):
    list_display = ('player', 'assessment_date', 'fitness_score', 'skill_score', 'tactical_score', 'overall_rating', 'assessed_by')
    list_filter = ('assessment_date', 'overall_rating')
    search_fields = ('player__user__first_name', 'player__user__last_name')
