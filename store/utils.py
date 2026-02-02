from functools import wraps
from django.shortcuts import redirect
from django.http import HttpResponseForbidden


def login_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not getattr(request, 'current_user', None):
            return redirect('/auth/login')
        return view_func(request, *args, **kwargs)
    return wrapper


def require_role(allowed_roles):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            roles = getattr(request, 'current_roles', set())
            if not roles.intersection(allowed_roles):
                return redirect('/403')
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator
