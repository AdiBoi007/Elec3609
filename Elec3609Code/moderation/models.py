"""
Moderation models for Campus Jobs Board.
"""
from django.db import models
from django.contrib.auth.models import User


class Report(models.Model):
    """Report for a job post."""
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('closed', 'Closed'),
    ]
    
    reporter = models.ForeignKey(User, on_delete=models.PROTECT, related_name='reports_filed')
    job_post = models.ForeignKey('jobs.JobPost', on_delete=models.PROTECT, related_name='reports')
    reason = models.TextField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='open')
    moderator_notes = models.TextField(blank=True)
    resolved_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='reports_resolved'
    )
    resolved_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Report by {self.reporter.username} on {self.job_post.title}"
    
    def resolve(self, moderator, notes=''):
        """Resolve this report."""
        from django.utils import timezone
        
        self.status = 'closed'
        self.moderator_notes = notes
        self.resolved_by = moderator
        self.resolved_at = timezone.now()
        self.save()
    
    @property
    def is_resolved(self):
        """Check if this report has been resolved."""
        return self.status == 'closed'
