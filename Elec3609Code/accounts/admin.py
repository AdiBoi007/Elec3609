"""
Admin configuration for accounts app.
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .models import Profile, MfaChallenge, LoginAttempt


class ProfileInline(admin.StackedInline):
    """Inline admin for Profile model."""
    model = Profile
    can_delete = False
    verbose_name_plural = 'Profile'


class CustomUserAdmin(UserAdmin):
    """Custom User admin with Profile inline."""
    inlines = (ProfileInline,)


class MfaChallengeAdmin(admin.ModelAdmin):
    """Admin for MFA challenges."""
    list_display = ['user', 'expires_at', 'consumed', 'created_at']
    list_filter = ['consumed', 'created_at']
    search_fields = ['user__username', 'user__email']
    readonly_fields = ['code_hash', 'created_at']


class LoginAttemptAdmin(admin.ModelAdmin):
    """Admin for login attempts."""
    list_display = ['username', 'ip_address', 'failed_attempts', 'last_attempt', 'locked_until']
    list_filter = ['locked_until', 'last_attempt']
    search_fields = ['username', 'ip_address']
    readonly_fields = ['last_attempt']


# Re-register UserAdmin
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)

# Register other models
admin.site.register(MfaChallenge, MfaChallengeAdmin)
admin.site.register(LoginAttempt, LoginAttemptAdmin)
