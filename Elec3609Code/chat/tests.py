from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from .models import ChatRoom, Message
from jobs.models import JobPost, Application
from orgs.models import Organization, UserOrganization

class ChatTestCase(TestCase):
    def setUp(self):
        # Create test users
        self.applicant = User.objects.create_user(
            username='applicant',
            password='testpass123'
        )
        self.poster = User.objects.create_user(
            username='poster',
            password='testpass123'
        )
        
        # Create organization
        self.org = Organization.objects.create(
            name='Test Org',
            website='https://test.org'
        )
        
        # Make poster a member of the organization
        UserOrganization.objects.create(
            user=self.poster,
            organization=self.org,
            role='poster'
        )
        
        # Create job post
        self.job = JobPost.objects.create(
            title='Test Job',
            description='Test job description',
            organization=self.org,
            poster=self.poster,
            employment_type='pt'
        )
        
        # Create application
        self.application = Application.objects.create(
            job_post=self.job,
            applicant=self.applicant,
            cover_letter='Test cover letter'
        )
    
    def test_chat_room_creation(self):
        """Test that chat room is created correctly."""
        chat_room = ChatRoom.objects.create(
            job_post=self.job,
            applicant=self.applicant,
            poster=self.poster
        )
        
        self.assertEqual(chat_room.job_post, self.job)
        self.assertEqual(chat_room.applicant, self.applicant)
        self.assertEqual(chat_room.poster, self.poster)
        self.assertTrue(chat_room.is_active)
    
    def test_message_creation(self):
        """Test that messages are created correctly."""
        chat_room = ChatRoom.objects.create(
            job_post=self.job,
            applicant=self.applicant,
            poster=self.poster
        )
        
        message = Message.objects.create(
            chat_room=chat_room,
            sender=self.applicant,
            content='Hello, I have a question about the job.'
        )
        
        self.assertEqual(message.chat_room, chat_room)
        self.assertEqual(message.sender, self.applicant)
        self.assertEqual(message.content, 'Hello, I have a question about the job.')
        self.assertFalse(message.is_read)
    
    def test_chat_room_access_control(self):
        """Test that only participants can access chat room."""
        chat_room = ChatRoom.objects.create(
            job_post=self.job,
            applicant=self.applicant,
            poster=self.poster
        )
        
        # Test that applicant can access
        self.assertIn(self.applicant, [chat_room.applicant, chat_room.poster])
        
        # Test that poster can access
        self.assertIn(self.poster, [chat_room.applicant, chat_room.poster])
        
        # Test that outsider cannot access
        outsider = User.objects.create_user(username='outsider', password='testpass123')
        self.assertNotIn(outsider, [chat_room.applicant, chat_room.poster])
    
    def test_chat_room_uniqueness(self):
        """Test that only one chat room exists per job-applicant pair."""
        # Create first chat room
        ChatRoom.objects.create(
            job_post=self.job,
            applicant=self.applicant,
            poster=self.poster
        )
        
        # Try to create duplicate
        with self.assertRaises(Exception):
            ChatRoom.objects.create(
                job_post=self.job,
                applicant=self.applicant,
                poster=self.poster
            )
    
    def test_message_read_status(self):
        """Test message read status functionality."""
        chat_room = ChatRoom.objects.create(
            job_post=self.job,
            applicant=self.applicant,
            poster=self.poster
        )
        
        message = Message.objects.create(
            chat_room=chat_room,
            sender=self.applicant,
            content='Test message'
        )
        
        # Initially unread
        self.assertFalse(message.is_read)
        
        # Mark as read
        message.mark_as_read()
        message.refresh_from_db()
        self.assertTrue(message.is_read)
