"""
Account models for Campus Jobs Board.
"""
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
import hashlib
import secrets


class Profile(models.Model):
    """User profile with additional information."""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    display_name = models.CharField(max_length=80)
    program = models.CharField(max_length=80)
    year = models.SmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10)]
    )
    resume_url = models.CharField(max_length=255, blank=True)
    
    def __str__(self):
        return f"{self.display_name} ({self.user.username})"


class MfaChallenge(models.Model):
    """MFA challenge for step-up authentication."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='mfa_challenges')
    code_hash = models.CharField(max_length=128)  # SHA-256 hash
    expires_at = models.DateTimeField()
    consumed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"MFA Challenge for {self.user.username} - {'Used' if self.consumed else 'Active'}"
    
    @classmethod
    def create_challenge(cls, user, code, expires_in_minutes=10):
        """Create a new MFA challenge."""
        expires_at = timezone.now() + timezone.timedelta(minutes=expires_in_minutes)
        code_hash = hashlib.sha256(code.encode()).hexdigest()
        
        return cls.objects.create(
            user=user,
            code_hash=code_hash,
            expires_at=expires_at
        )
    
    def is_valid(self, code):
        """Check if the provided code is valid."""
        if self.consumed or timezone.now() > self.expires_at:
            return False
        
        code_hash = hashlib.sha256(code.encode()).hexdigest()
        return code_hash == self.code_hash
    
    def consume(self):
        """Mark this challenge as consumed."""
        self.consumed = True
        self.save()


class LoginAttempt(models.Model):
    """Track login attempts for rate limiting."""
    username = models.CharField(max_length=150)
    ip_address = models.GenericIPAddressField()
    failed_attempts = models.PositiveIntegerField(default=0)
    last_attempt = models.DateTimeField(auto_now=True)
    locked_until = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        unique_together = ['username', 'ip_address']
    
    def __str__(self):
        return f"Login attempts for {self.username} from {self.ip_address}"
    
    def is_locked(self):
        """Check if this username/IP combination is currently locked."""
        if self.locked_until and timezone.now() < self.locked_until:
            return True
        return False
    
    def record_failed_attempt(self, lockout_minutes=10):
        """Record a failed login attempt and potentially lock the account."""
        self.failed_attempts += 1
        self.last_attempt = timezone.now()
        
        if self.failed_attempts >= 5:  # Lock after 5 failed attempts
            self.locked_until = timezone.now() + timezone.timedelta(minutes=lockout_minutes)
        
        self.save()
    
    def record_successful_attempt(self):
        """Record a successful login attempt and reset counters."""
        self.failed_attempts = 0
        self.locked_until = None
        self.last_attempt = timezone.now()
        self.save()
