"""
Organization models for Campus Jobs Board.
"""
from django.db import models
from django.contrib.auth.models import User


class Organization(models.Model):
    """Organization that can post jobs."""
    name = models.CharField(max_length=120)
    website = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name


class UserOrganization(models.Model):
    """Many-to-many relationship between User and Organization with role."""
    ROLE_CHOICES = [
        ('owner', 'Owner'),
        ('poster', 'Poster'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='organization_memberships')
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='user_memberships')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='poster')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'organization']
        verbose_name = 'User Organization Membership'
        verbose_name_plural = 'User Organization Memberships'
    
    def __str__(self):
        return f"{self.user.username} - {self.organization.name} ({self.get_role_display()})"
    
    @property
    def can_post_jobs(self):
        """Check if user can post jobs for this organization."""
        return self.role in ['owner', 'poster']
    
    @property
    def can_manage_organization(self):
        """Check if user can manage this organization."""
        return self.role == 'owner'
