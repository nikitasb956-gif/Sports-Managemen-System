from django.contrib import messages
from django.contrib.auth.models import User
from django.shortcuts import redirect
from allauth.exceptions import ImmediateHttpResponse
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter


class AuthorizedSocialAccountAdapter(DefaultSocialAccountAdapter):
    """
    Links verified Google Sign-In emails to existing Admin-authorized accounts
    and blocks unknown/unauthorized emails from creating unapproved accounts.
    """

    def pre_social_login(self, request, sociallogin):
        if sociallogin.is_existing:
            return

        email = (sociallogin.user.email or '').strip()
        if not email:
            messages.error(request, "Google account did not provide a valid email address.")
            raise ImmediateHttpResponse(redirect('login'))

        existing_user = User.objects.filter(email__iexact=email).first()
        if existing_user:
            # Verify account has an authorized role
            is_authorized = existing_user.is_superuser or existing_user.is_staff
            if not is_authorized and hasattr(existing_user, 'userprofile'):
                is_authorized = existing_user.userprofile.role in ['ADMIN', 'COACH', 'PLAYER']

            if is_authorized:
                sociallogin.connect(request, existing_user)
                return

        messages.error(
            request,
            f"Access Denied: No authorized account found for '{email}'. Ask the Sports Administrator to register your email first."
        )
        raise ImmediateHttpResponse(redirect('login'))
