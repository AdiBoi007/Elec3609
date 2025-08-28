from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from jobs.models import JobPost, Application

class ChatRoom(models.Model):
    """Chat room between a job poster and an applicant."""
    job_post = models.ForeignKey(JobPost, on_delete=models.CASCADE, related_name='chat_rooms')
    applicant = models.ForeignKey(User, on_delete=models.CASCADE, related_name='applicant_chats')
    poster = models.ForeignKey(User, on_delete=models.CASCADE, related_name='poster_chats')
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        unique_together = ['job_post', 'applicant']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Chat: {self.job_post.title} - {self.applicant.username} & {self.poster.username}"
    
    def clean(self):
        # Ensure applicant and poster are different users
        if self.applicant == self.poster:
            raise ValidationError("Applicant and poster cannot be the same user.")
        
        # Ensure applicant has applied to this job
        if not Application.objects.filter(
            applicant=self.applicant,
            job_post=self.job_post
        ).exists():
            raise ValidationError("Applicant must have applied to this job to start a chat.")
    
    @property
    def other_participant(self, user):
        """Get the other participant in the chat."""
        if user == self.applicant:
            return self.poster
        elif user == self.poster:
            return self.applicant
        return None
    
    @property
    def unread_count_for_user(self, user):
        """Get unread message count for a specific user."""
        return self.messages.filter(
            sender__in=[self.applicant, self.poster],
            is_read=False
        ).exclude(
            sender=user
        ).count()

class Message(models.Model):
    """Individual message in a chat room."""
    chat_room = models.ForeignKey(ChatRoom, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    content = models.TextField(max_length=1000)
    timestamp = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['timestamp']
    
    def __str__(self):
        return f"{self.sender.username}: {self.content[:50]}..."
    
    def clean(self):
        # Ensure sender is a participant in the chat
        if self.sender not in [self.chat_room.applicant, self.chat_room.poster]:
            raise ValidationError("Sender must be a participant in this chat room.")
    
    def mark_as_read(self):
        """Mark this message as read."""
        self.is_read = True
        self.save(update_fields=['is_read'])

class ChatNotification(models.Model):
    """Notification for new messages in chat."""
    NOTIFICATION_TYPES = [
        ('new_message', 'New Message'),
        ('chat_started', 'Chat Started'),
        ('application_update', 'Application Update'),
    ]
    
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chat_notifications')
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_notifications')
    chat_room = models.ForeignKey(ChatRoom, on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.notification_type} for {self.recipient.username}"
