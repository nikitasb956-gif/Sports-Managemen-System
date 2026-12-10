from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages

def get_user_role(user):
    """Utility to retrieve role safely."""
    if not user.is_authenticated:
        return None
    if user.is_superuser:
        return 'ADMIN'
    try:
        return user.userprofile.role
    except Exception:
        if user.is_staff:
            return 'ADMIN'
        return None

def role_required(allowed_roles=None):
    """
    Decorator for views that checks whether the logged-in user belongs to allowed_roles.
    """
    if allowed_roles is None:
        allowed_roles = ['ADMIN', 'COACH', 'PLAYER']
    
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                messages.warning(request, "Please log in to access this page.")
                return redirect('login')
            
            user_role = get_user_role(request.user)
            if user_role in allowed_roles:
                return view_func(request, *args, **kwargs)
            
            messages.error(request, "Unauthorized access! You do not have permission to view that resource.")
            return redirect('dashboard_redirect')
        return _wrapped_view
    return decorator

def admin_required(view_func):
    """Restricts view to Administrator only."""
    return role_required(['ADMIN'])(view_func)

def coach_required(view_func):
    """Restricts view to Coaches (and Admins)."""
    return role_required(['ADMIN', 'COACH'])(view_func)

def player_required(view_func):
    """Restricts view to Players (and Admins)."""
    return role_required(['ADMIN', 'PLAYER'])(view_func)
