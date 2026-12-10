from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm
from .models import (
    UserProfile, Sport, Team, TeamMembership, 
    TrainingSchedule, Attendance, SportsEvent, Performance
)

class BootstrapFormMixin:
    """Helper mixin to automatically apply Bootstrap 5 form classes to all fields."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs['class'] = 'form-check-input'
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs['class'] = 'form-select'
            else:
                field.widget.attrs['class'] = 'form-control'
            
            # Default placeholder from label
            if not field.widget.attrs.get('placeholder') and field.label:
                field.widget.attrs['placeholder'] = f"Enter {field.label}"


class LoginForm(AuthenticationForm):
    """Custom Login Form with Bootstrap classes."""
    username = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username or Email'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'})
    )


class PlayerRegistrationForm(forms.ModelForm):
    """Self-registration form for Players."""
    username = forms.CharField(
        max_length=150, 
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Choose username'})
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'student@college.edu'})
    )
    first_name = forms.CharField(
        max_length=150, 
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First Name'})
    )
    last_name = forms.CharField(
        max_length=150, 
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last Name'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Create strong password'}),
        help_text="Minimum 6 characters"
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Confirm password'})
    )

    class Meta:
        model = UserProfile
        fields = ['gender', 'phone', 'date_of_birth', 'address', 'blood_group', 'emergency_contact', 'specialization_or_position', 'profile_pic']
        widgets = {
            'gender': forms.Select(attrs={'class': 'form-select'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+91 9876543210'}),
            'date_of_birth': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Current residential / hostel address'}),
            'blood_group': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. O+, B+, A+'}),
            'emergency_contact': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Parent/Guardian phone number'}),
            'specialization_or_position': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Fast Bowler, Point Guard, Striker'}),
            'profile_pic': forms.FileInput(attrs={'class': 'form-control'}),
        }

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("This username is already taken. Please choose another.")
        return username

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("This email is already registered.")
        return email

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', "Passwords do not match!")
        return cleaned_data


class UserProfileUpdateForm(BootstrapFormMixin, forms.ModelForm):
    """Form to edit profile fields for any user role."""
    first_name = forms.CharField(max_length=150, required=True)
    last_name = forms.CharField(max_length=150, required=True)
    email = forms.EmailField(required=True)

    class Meta:
        model = UserProfile
        fields = ['gender', 'phone', 'date_of_birth', 'blood_group', 'emergency_contact', 'specialization_or_position', 'address', 'profile_pic']
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
            'address': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.user:
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name
            self.fields['email'].initial = self.instance.user.email

    def save(self, commit=True):
        profile = super().save(commit=False)
        user = profile.user
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            profile.save()
        return profile


class CoachManagementForm(BootstrapFormMixin, forms.ModelForm):
    """Admin form to create or update a Coach."""
    username = forms.CharField(max_length=150, required=True)
    first_name = forms.CharField(max_length=150, required=True)
    last_name = forms.CharField(max_length=150, required=True)
    email = forms.EmailField(required=True)
    password = forms.CharField(
        widget=forms.PasswordInput(), 
        required=False, 
        help_text="Leave blank to keep existing password when updating."
    )

    class Meta:
        model = UserProfile
        fields = ['phone', 'gender', 'date_of_birth', 'specialization_or_position', 'address', 'profile_pic']
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
            'address': forms.Textarea(attrs={'rows': 2}),
        }


class PlayerManagementForm(BootstrapFormMixin, forms.ModelForm):
    """Admin form to create or update a Player."""
    username = forms.CharField(max_length=150, required=True)
    first_name = forms.CharField(max_length=150, required=True)
    last_name = forms.CharField(max_length=150, required=True)
    email = forms.EmailField(required=True)
    password = forms.CharField(
        widget=forms.PasswordInput(), 
        required=False,
        help_text="Leave blank to keep existing password when updating."
    )

    class Meta:
        model = UserProfile
        fields = ['gender', 'phone', 'date_of_birth', 'blood_group', 'emergency_contact', 'specialization_or_position', 'address', 'profile_pic']
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
            'address': forms.Textarea(attrs={'rows': 2}),
        }


class SportForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Sport
        fields = ['name', 'category_type', 'max_team_members', 'description', 'rules', 'is_active']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Brief description of the sport...'}),
            'rules': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Key college rules, squad requirements...'}),
        }


class TeamForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Team
        fields = ['name', 'sport', 'coach', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Team objectives, notes...'}),
        }


class TeamMembershipForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = TeamMembership
        fields = ['team', 'player', 'jersey_number', 'position', 'is_captain']


class TrainingScheduleForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = TrainingSchedule
        fields = ['team', 'title', 'date', 'start_time', 'end_time', 'venue_or_ground', 'status', 'description']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'start_time': forms.TimeInput(attrs={'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'type': 'time'}),
            'description': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Session focus or drill notes...'}),
        }


class SportsEventForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = SportsEvent
        fields = ['title', 'sport', 'event_type', 'start_date', 'end_date', 'venue', 'organized_by', 'status', 'participating_teams', 'description']
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
            'participating_teams': forms.SelectMultiple(attrs={'class': 'form-select', 'size': 5}),
            'description': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Event tournament rules, prizes, schedule...'}),
        }


class PerformanceForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Performance
        fields = [
            'player', 'training_schedule', 'event', 'assessment_date', 
            'fitness_score', 'skill_score', 'tactical_score', 'overall_rating', 
            'strengths', 'areas_for_improvement', 'feedback'
        ]
        widgets = {
            'assessment_date': forms.DateInput(attrs={'type': 'date'}),
            'fitness_score': forms.NumberInput(attrs={'step': '0.5', 'min': '0', 'max': '10', 'placeholder': '0 - 10'}),
            'skill_score': forms.NumberInput(attrs={'step': '0.5', 'min': '0', 'max': '10', 'placeholder': '0 - 10'}),
            'tactical_score': forms.NumberInput(attrs={'step': '0.5', 'min': '0', 'max': '10', 'placeholder': '0 - 10'}),
            'overall_rating': forms.NumberInput(attrs={'step': '0.1', 'min': '0', 'max': '10', 'placeholder': 'Auto-calculated if left blank'}),
            'strengths': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Key player strengths shown...'}),
            'areas_for_improvement': forms.Textarea(attrs={'rows': 2, 'placeholder': 'What needs more focus...'}),
            'feedback': forms.Textarea(attrs={'rows': 2, 'placeholder': 'Coach feedback & recommendations...'}),
        }
