from django.contrib.auth.models import Group
from orgs.models import UserOrganization

def is_moderator(user) -> bool:
    return user.is_authenticated and (
        user.is_staff or user.groups.filter(name="moderator").exists()
    )

def is_poster(user) -> bool:
    return user.is_authenticated and UserOrganization.objects.filter(
        user=user, role="poster"
    ).exists()
