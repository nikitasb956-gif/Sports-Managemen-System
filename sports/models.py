from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone

class UserProfile(models.Model):
    """
    Extends the default Django User model with Role-Based attributes,
    contact information, and sports player/coach details.
    """
    ROLE_CHOICES = (
        ('ADMIN', 'Administrator'),
        ('COACH', 'Coach'),
        ('PLAYER', 'Player'),
    )

    GENDER_CHOICES = (
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    )

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='userprofile')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='PLAYER')
    phone = models.CharField(max_length=15, blank=True, null=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, default='M')
    date_of_birth = models.DateField(blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    blood_group = models.CharField(max_length=5, blank=True, null=True)
    emergency_contact = models.CharField(max_length=50, blank=True, null=True)
    specialization_or_position = models.CharField(
        max_length=100, 
        blank=True, 
        null=True, 
        help_text="e.g. Forward, Goalkeeper, Head Coach, All-Rounder"
    )
    profile_pic = models.ImageField(upload_to='profiles/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        full_name = self.user.get_full_name()
        return f"{full_name if full_name else self.user.username} ({self.get_role_display()})"


class Sport(models.Model):
    """
    Represents sports offered in the college/club (e.g. Basketball, Cricket, Football).
    """
    CATEGORY_CHOICES = (
        ('OUTDOOR', 'Outdoor Sport'),
        ('INDOOR', 'Indoor Sport'),
    )

    name = models.CharField(max_length=100, unique=True)
    category_type = models.CharField(max_length=10, choices=CATEGORY_CHOICES, default='OUTDOOR')
    description = models.TextField(blank=True)
    max_team_members = models.PositiveIntegerField(default=11, help_text="Standard squad size")
    rules = models.TextField(blank=True, help_text="Brief rules and guidelines")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.get_category_type_display()})"


class Team(models.Model):
    """
    Represents a college sports team/squad linked to a specific sport and coached by a Coach.
    """
    name = models.CharField(max_length=100, unique=True)
    sport = models.ForeignKey(Sport, on_delete=models.CASCADE, related_name='teams')
    coach = models.ForeignKey(
        UserProfile, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        limit_choices_to={'role': 'COACH'},
        related_name='coached_teams'
    )
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} - {self.sport.name}"

    @property
    def member_count(self):
        return self.memberships.count()


class TeamMembership(models.Model):
    """
    Connects a Player to a Team with specific position, jersey number, and captain status.
    """
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='memberships')
    player = models.ForeignKey(
        UserProfile, 
        on_delete=models.CASCADE, 
        limit_choices_to={'role': 'PLAYER'},
        related_name='team_memberships'
    )
    jersey_number = models.PositiveIntegerField(blank=True, null=True)
    position = models.CharField(max_length=50, blank=True, null=True, help_text="e.g. Striker, Point Guard, Bowler")
    is_captain = models.BooleanField(default=False)
    joined_at = models.DateField(default=timezone.now)

    class Meta:
        unique_together = ('team', 'player')
        ordering = ['-is_captain', 'jersey_number']

    def __str__(self):
        return f"{self.player.user.get_full_name() or self.player.user.username} in {self.team.name}"


class TrainingSchedule(models.Model):
    """
    Training and practice sessions scheduled for teams.
    """
    STATUS_CHOICES = (
        ('SCHEDULED', 'Scheduled'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    )

    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='training_schedules')
    title = models.CharField(max_length=150, help_text="e.g. Endurance & Speed Drills, Tactical Review")
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    venue_or_ground = models.CharField(max_length=150, default="College Main Ground")
    description = models.TextField(blank=True)
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default='SCHEDULED')
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', '-start_time']

    def __str__(self):
        return f"{self.title} - {self.team.name} ({self.date})"


class Attendance(models.Model):
    """
    Attendance records for players per training schedule.
    Enforces a unique constraint to prevent duplicate attendance entries.
    """
    STATUS_CHOICES = (
        ('PRESENT', 'Present'),
        ('ABSENT', 'Absent'),
        ('LATE', 'Late'),
        ('EXCUSED', 'Excused / On Leave'),
    )

    training_schedule = models.ForeignKey(
        TrainingSchedule, 
        on_delete=models.CASCADE, 
        related_name='attendances'
    )
    player = models.ForeignKey(
        UserProfile, 
        on_delete=models.CASCADE, 
        limit_choices_to={'role': 'PLAYER'},
        related_name='attendance_records'
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PRESENT')
    remarks = models.CharField(max_length=255, blank=True, null=True)
    marked_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    marked_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('training_schedule', 'player')
        ordering = ['player__user__first_name', 'player__user__last_name']

    def __str__(self):
        return f"{self.player} - {self.training_schedule} [{self.get_status_display()}]"


class SportsEvent(models.Model):
    """
    Tournaments, inter-college meets, friendly matches and competitions.
    """
    EVENT_TYPES = (
        ('TOURNAMENT', 'Inter-College Tournament'),
        ('FRIENDLY_MATCH', 'Friendly Practice Match'),
        ('COLLEGE_MEET', 'Annual Sports Meet'),
        ('TRIALS', 'Selection Trials'),
    )

    STATUS_CHOICES = (
        ('UPCOMING', 'Upcoming'),
        ('ONGOING', 'Ongoing'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    )

    title = models.CharField(max_length=150)
    sport = models.ForeignKey(Sport, on_delete=models.CASCADE, related_name='events')
    event_type = models.CharField(max_length=15, choices=EVENT_TYPES, default='TOURNAMENT')
    start_date = models.DateField()
    end_date = models.DateField()
    venue = models.CharField(max_length=150)
    organized_by = models.CharField(max_length=150, default='College Sports Council')
    description = models.TextField(blank=True)
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default='UPCOMING')
    participating_teams = models.ManyToManyField(Team, blank=True, related_name='events')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-start_date']

    def __str__(self):
        return f"{self.title} ({self.get_status_display()})"


class Performance(models.Model):
    """
    Evaluation metrics for players assessed by coaches or admin.
    """
    player = models.ForeignKey(
        UserProfile, 
        on_delete=models.CASCADE, 
        limit_choices_to={'role': 'PLAYER'},
        related_name='performance_ratings'
    )
    training_schedule = models.ForeignKey(
        TrainingSchedule, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='performances'
    )
    event = models.ForeignKey(
        SportsEvent, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='performances'
    )
    assessment_date = models.DateField(default=timezone.now)
    fitness_score = models.DecimalField(
        max_digits=4, 
        decimal_places=1, 
        validators=[MinValueValidator(0.0), MaxValueValidator(10.0)],
        help_text="Score out of 10.0"
    )
    skill_score = models.DecimalField(
        max_digits=4, 
        decimal_places=1, 
        validators=[MinValueValidator(0.0), MaxValueValidator(10.0)],
        help_text="Score out of 10.0"
    )
    tactical_score = models.DecimalField(
        max_digits=4, 
        decimal_places=1, 
        validators=[MinValueValidator(0.0), MaxValueValidator(10.0)],
        help_text="Score out of 10.0"
    )
    overall_rating = models.DecimalField(
        max_digits=4, 
        decimal_places=1, 
        validators=[MinValueValidator(0.0), MaxValueValidator(10.0)],
        help_text="Overall performance rating (0-10)"
    )
    strengths = models.TextField(blank=True)
    areas_for_improvement = models.TextField(blank=True)
    feedback = models.TextField(blank=True, help_text="Coach remarks and action items")
    assessed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-assessment_date', '-created_at']

    def save(self, *args, **kwargs):
        # Auto-calculate overall rating if not explicitly specified
        if not self.overall_rating:
            self.overall_rating = round((float(self.fitness_score) + float(self.skill_score) + float(self.tactical_score)) / 3.0, 1)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.player} Rating: {self.overall_rating}/10 on {self.assessment_date}"
