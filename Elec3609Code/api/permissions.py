from rest_framework.permissions import BasePermission, SAFE_METHODS
from accounts.roles import is_poster, is_moderator

class IsPoster(BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and is_poster(request.user)

class IsModerator(BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and is_moderator(request.user)

class IsOwnerOrReadOnly(BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS: 
            return True
        return obj.poster_id == request.user.id
