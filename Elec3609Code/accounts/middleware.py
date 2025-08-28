"""
Custom middleware for accounts app.
"""
from django.shortcuts import redirect
from django.urls import reverse
from django.contrib import messages
from django.utils import timezone
from django.conf import settings
from django.core.cache import cache
from .models import LoginAttempt
import time


class MFAMiddleware:
    """Middleware to enforce MFA for privileged actions."""
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Check if user is authenticated and trying to access privileged actions
        if (request.user.is_authenticated and 
            self._is_privileged_action(request) and
            not self._has_valid_mfa_session(request)):
            
            # Redirect to MFA verification
            messages.warning(request, 'MFA verification required for this action.')
            return redirect(f"{reverse('accounts:mfa_verify')}?next={request.path}")
        
        response = self.get_response(request)
        return response
    
    def _is_privileged_action(self, request):
        """Check if the current request is for a privileged action."""
        privileged_paths = [
            '/jobs/new/',
            '/jobs/edit/',
            '/moderator/',
            '/api/jobs/',
        ]
        
        path = request.path
        return any(path.startswith(prefix) for prefix in privileged_paths)
    
    def _has_valid_mfa_session(self, request):
        """Check if user has a valid MFA session."""
        mfa_verified_at = request.session.get('mfa_verified_at')
        if not mfa_verified_at:
            return False
        
        # Check if MFA verification is still valid
        try:
            verified_time = timezone.datetime.fromisoformat(mfa_verified_at.replace('Z', '+00:00'))
            timeout_minutes = getattr(settings, 'MFA_TIMEOUT_MINUTES', 10)
            return (timezone.now() - verified_time).total_seconds() < timeout_minutes * 60
        except (ValueError, TypeError):
            return False


class RateLimitMiddleware:
    """Middleware for login rate limiting."""
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Only apply rate limiting to login attempts
        if request.path == reverse('accounts:login') and request.method == 'POST':
            username = request.POST.get('username', '')
            ip_address = self._get_client_ip(request)
            
            if self._is_rate_limited(username, ip_address):
                messages.error(request, 'Too many failed login attempts. Please try again later.')
                return redirect('accounts:login')
        
        response = self.get_response(request)
        return response
    
    def _get_client_ip(self, request):
        """Get the client's IP address."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
    
    def _is_rate_limited(self, username, ip_address):
        """Check if the username/IP combination is rate limited."""
        if not username or not ip_address:
            return False
        
        # Get or create login attempt record
        login_attempt, created = LoginAttempt.objects.get_or_create(
            username=username,
            ip_address=ip_address,
            defaults={'failed_attempts': 0}
        )
        
        # Check if currently locked
        if login_attempt.is_locked():
            return True
        
        return False
