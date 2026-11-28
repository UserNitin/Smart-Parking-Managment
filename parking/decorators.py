"""Role-based access decorators for views."""

from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect

from .models import UserProfile


def role_required(*allowed_roles):
    """
    Restrict a view to logged-in users whose profile role is in allowed_roles.
    Usage: @role_required(UserProfile.ROLE_ATTENDANT)
    """

    def decorator(view_func):
        @login_required
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            profile = getattr(request.user, 'profile', None)
            if profile is None or profile.role not in allowed_roles:
                messages.error(request, 'You do not have permission to access that page.')
                return redirect('home')
            return view_func(request, *args, **kwargs)

        return _wrapped

    return decorator
