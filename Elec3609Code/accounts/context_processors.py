from .roles import is_moderator, is_poster

def role_flags(request):
    u = request.user
    return {
        "is_auth": u.is_authenticated,
        "is_poster": is_poster(u),
        "is_moderator": is_moderator(u),
    }
