from django.test import TestCase, Client
from django.contrib.auth.models import User, Group
from orgs.models import Organization, UserOrganization
from accounts.roles import is_moderator, is_poster

class RolePermissionTests(TestCase):
    def setUp(self):
        # Create test users
        self.student = User.objects.create_user(username='student', password='testpass')
        self.poster = User.objects.create_user(username='poster', password='testpass')
        self.moderator = User.objects.create_user(username='moderator', password='testpass')
        
        # Create organization and assign poster role
        self.org = Organization.objects.create(name='Test Org')
        UserOrganization.objects.create(user=self.poster, organization=self.org, role='poster')
        
        # Add moderator to group
        moderator_group = Group.objects.create(name='moderator')
        self.moderator.groups.add(moderator_group)
        
        # Create clients
        self.student_client = Client()
        self.poster_client = Client()
        self.moderator_client = Client()
        
        # Login clients
        self.student_client.login(username='student', password='testpass')
        self.poster_client.login(username='poster', password='testpass')
        self.moderator_client.login(username='moderator', password='testpass')

    def test_role_functions(self):
        """Test that role checking functions work correctly."""
        self.assertFalse(is_poster(self.student))
        self.assertTrue(is_poster(self.poster))
        self.assertFalse(is_poster(self.moderator))
        
        self.assertFalse(is_moderator(self.student))
        self.assertFalse(is_moderator(self.poster))
        self.assertTrue(is_moderator(self.moderator))

    def test_student_cannot_access_privileged_pages(self):
        """Test that students cannot access poster/moderator pages."""
        # Student should not be able to access post job page
        response = self.student_client.get('/new/')
        self.assertEqual(response.status_code, 302)  # Redirect to home
        
        # Student should not be able to access moderation
        response = self.student_client.get('/moderator/reports/')
        self.assertEqual(response.status_code, 302)  # Redirect to home

    def test_poster_can_access_post_job(self):
        """Test that posters can access job posting."""
        response = self.poster_client.get('/new/')
        # Should redirect to MFA verification first
        self.assertEqual(response.status_code, 302)
        self.assertIn('mfa/verify', response.url)

    def test_moderator_can_access_reports(self):
        """Test that moderators can access reports."""
        response = self.moderator_client.get('/moderator/reports/')
        # Should redirect to MFA verification first
        self.assertEqual(response.status_code, 302)
        self.assertIn('mfa/verify', response.url)
