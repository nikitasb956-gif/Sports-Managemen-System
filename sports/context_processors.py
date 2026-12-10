def user_role_context(request):
    """
    Context processor to inject current user's profile and role flags into all templates.
    """
    context = {
        'is_app_admin': False,
        'is_coach': False,
        'is_player': False,
        'current_profile': None,
    }
    
    if request.user.is_authenticated:
        if request.user.is_superuser:
            context['is_app_admin'] = True
        try:
            profile = request.user.userprofile
            context['current_profile'] = profile
            if profile.role == 'ADMIN':
                context['is_app_admin'] = True
            elif profile.role == 'COACH':
                context['is_coach'] = True
            elif profile.role == 'PLAYER':
                context['is_player'] = True
        except Exception:
            if request.user.is_staff or request.user.is_superuser:
                context['is_app_admin'] = True
                
    return context
