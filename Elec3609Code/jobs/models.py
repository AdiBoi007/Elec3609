"""
Job-related models for Campus Jobs Board.
"""
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import FileExtensionValidator
from django.utils import timezone
import os


class Location(models.Model):
    """Location selected from external API."""
    display_name = models.CharField(max_length=120)
    lat = models.DecimalField(max_digits=9, decimal_places=6)
    lon = models.DecimalField(max_digits=9, decimal_places=6)
    provider_id = models.CharField(max_length=64)
    raw_json = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.display_name


class Tag(models.Model):
    """Job tags for categorization."""
    name = models.CharField(max_length=40, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name


class JobPost(models.Model):
    """Job posting."""
    EMPLOYMENT_TYPE_CHOICES = [
        ('ft', 'Full Time'),
        ('pt', 'Part Time'),
        ('casual', 'Casual'),
        ('intern', 'Internship'),
    ]
    
    organization = models.ForeignKey('orgs.Organization', on_delete=models.PROTECT, related_name='job_posts')
    poster = models.ForeignKey(User, on_delete=models.PROTECT, related_name='posted_jobs')
    location = models.ForeignKey(Location, on_delete=models.SET_NULL, null=True, blank=True, related_name='job_posts')
    title = models.CharField(max_length=120)
    description = models.TextField()
    employment_type = models.CharField(max_length=10, choices=EMPLOYMENT_TYPE_CHOICES)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Many-to-many with tags
    tags = models.ManyToManyField(Tag, through='JobPostTag', related_name='job_posts')
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} at {self.organization.name}"
    
    def can_edit(self, user):
        """Check if user can edit this job post."""
        if user.is_superuser:
            return True
        return user == self.poster or user.organization_memberships.filter(
            organization=self.organization,
            role__in=['owner', 'poster']
        ).exists()


class JobPostTag(models.Model):
    """Many-to-many relationship between JobPost and Tag."""
    job_post = models.ForeignKey(JobPost, on_delete=models.CASCADE, related_name='job_post_tags')
    tag = models.ForeignKey(Tag, on_delete=models.CASCADE, related_name='job_post_tags')
    
    class Meta:
        unique_together = ['job_post', 'tag']
    
    def __str__(self):
        return f"{self.job_post.title} - {self.tag.name}"


class Application(models.Model):
    """Job application."""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
    ]
    
    job_post = models.ForeignKey(JobPost, on_delete=models.PROTECT, related_name='applications')
    applicant = models.ForeignKey(User, on_delete=models.PROTECT, related_name='job_applications')
    cover_letter = models.TextField(max_length=4000)
    resume_url = models.CharField(max_length=255)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['job_post', 'applicant']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.applicant.username} applied to {self.job_post.title}"
    
    def clean(self):
        """Validate that user hasn't already applied to this job."""
        from django.core.exceptions import ValidationError
        if Application.objects.filter(
            job_post=self.job_post,
            applicant=self.applicant
        ).exclude(pk=self.pk).exists():
            raise ValidationError('You have already applied to this job.')


class Bookmark(models.Model):
    """User bookmark for a job post."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookmarks')
    job_post = models.ForeignKey(JobPost, on_delete=models.CASCADE, related_name='bookmarks')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'job_post']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} bookmarked {self.job_post.title}"


def resume_upload_path(instance, filename):
    """Generate upload path for resumes."""
    # Ensure filename is safe and unique
    name, ext = os.path.splitext(filename)
    safe_name = f"{instance.applicant.username}_{instance.job_post.id}_{int(timezone.now().timestamp())}{ext}"
    return f"resumes/{safe_name}"


class ResumeFile(models.Model):
    """Resume file upload."""
    application = models.OneToOneField(Application, on_delete=models.CASCADE, related_name='resume_file')
    file = models.FileField(
        upload_to=resume_upload_path,
        validators=[FileExtensionValidator(allowed_extensions=['pdf'])],
        help_text='PDF files only, max 5MB'
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Resume for {self.application.applicant.username} - {self.application.job_post.title}"
    
    def clean(self):
        """Validate file size."""
        from django.core.exceptions import ValidationError
        if self.file and self.file.size > 5 * 1024 * 1024:  # 5MB
            raise ValidationError('File size must be under 5MB.')
