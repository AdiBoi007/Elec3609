from functools import wraps
from django.shortcuts import redirect
from django.utils import timezone
from datetime import timedelta

def require_stepup_mfa(minutes=30):
    def deco(view):
        @wraps(view)
        def _w(req, *a, **kw):
            ts = req.session.get("mfa_verified_at")
            if not ts or (timezone.now() - timezone.datetime.fromisoformat(ts)) > timedelta(minutes=minutes):
                req.session["mfa_next"] = req.get_full_path()
                return redirect("accounts:mfa_verify")
            return view(req, *a, **kw)
        return _w
    return deco
