from functools import wraps
from django.shortcuts import redirect
from django.conf import settings
from .roles import is_moderator, is_poster

def login_required_view(view):
    @wraps(view)
    def _w(req, *a, **kw):
        if not req.user.is_authenticated:
            return redirect(f"{settings.LOGIN_URL}?next={req.get_full_path()}")
        return view(req, *a, **kw)
    return _w

def require_poster(view):
    @wraps(view)
    def _w(req, *a, **kw):
        if not req.user.is_authenticated: 
            return redirect(f"{settings.LOGIN_URL}?next={req.path}")
        if not is_poster(req.user): 
            return redirect("jobs:home")
        return view(req, *a, **kw)
    return _w

def require_moderator(view):
    @wraps(view)
    def _w(req, *a, **kw):
        if not req.user.is_authenticated: 
            return redirect(f"{settings.LOGIN_URL}?next={req.path}")
        if not is_moderator(req.user): 
            return redirect("jobs:home")
        return view(req, *a, **kw)
    return _w
