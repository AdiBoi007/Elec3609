"""
Management command to set up production environment.
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password
from orgs.models import Organization
from jobs.models import Tag, Location
from accounts.models import Profile


class Command(BaseCommand):
    help = 'Set up production environment with essential data'

    def handle(self, *args, **options):
        self.stdout.write('Setting up production environment...')
        
        # Create superuser if it doesn't exist
        if not User.objects.filter(is_superuser=True).exists():
            self.stdout.write('Creating superuser...')
            superuser = User.objects.create_superuser(
                username='admin',
                email='admin@parttimejob.in',
                password='admin123456'  # CHANGE THIS IN PRODUCTION!
            )
            self.stdout.write(
                self.style.SUCCESS(f'Superuser created: {superuser.username}')
            )
        else:
            self.stdout.write('Superuser already exists')
        
        # Create essential organizations
        orgs_data = [
            {'name': 'PartTimeJob.in', 'website': 'https://parttimejob.in'},
            {'name': 'University of Technology', 'website': 'https://university.edu'},
            {'name': 'TechCorp', 'website': 'https://techcorp.com'},
        ]
        
        for org_data in orgs_data:
            org, created = Organization.objects.get_or_create(
                name=org_data['name'],
                defaults={'website': org_data['website']}
            )
            if created:
                self.stdout.write(f'Created organization: {org.name}')
        
        # Create essential tags
        tags_data = [
            'Python', 'Django', 'React', 'JavaScript', 'Web Development',
            'Mobile Development', 'Data Science', 'Marketing', 'Design',
            'Customer Service', 'Sales', 'Administration', 'Teaching'
        ]
        
        for tag_name in tags_data:
            tag, created = Tag.objects.get_or_create(name=tag_name)
            if created:
                self.stdout.write(f'Created tag: {tag.name}')
        
        # Create essential locations
        locations_data = [
            {'name': 'Sydney CBD', 'lat': -33.8688, 'lon': 151.2093},
            {'name': 'Melbourne CBD', 'lat': -37.8136, 'lon': 144.9631},
            {'name': 'Brisbane CBD', 'lat': -27.4698, 'lon': 153.0251},
            {'name': 'Perth CBD', 'lat': -31.9505, 'lon': 115.8605},
            {'name': 'Adelaide CBD', 'lat': -34.9285, 'lon': 138.6007},
        ]
        
        for loc_data in locations_data:
            location, created = Location.objects.get_or_create(
                display_name=loc_data['name'],
                defaults={
                    'lat': loc_data['lat'],
                    'lon': loc_data['lon'],
                    'provider_id': f'prod_{loc_data["name"].lower().replace(" ", "_")}',
                    'raw_json': {
                        'display_name': loc_data['name'],
                        'lat': loc_data['lat'],
                        'lon': loc_data['lon'],
                        'type': 'city'
                    }
                }
            )
            if created:
                self.stdout.write(f'Created location: {location.display_name}')
        
        # Create demo users for testing
        demo_users = [
            {'username': 'demo_student', 'email': 'student@demo.com', 'password': 'demo123'},
            {'username': 'demo_poster', 'email': 'poster@demo.com', 'password': 'demo123'},
            {'username': 'demo_moderator', 'email': 'moderator@demo.com', 'password': 'demo123'},
        ]
        
        for user_data in demo_users:
            user, created = User.objects.get_or_create(
                username=user_data['username'],
                defaults={
                    'email': user_data['email'],
                    'password': make_password(user_data['password']),
                    'is_active': True
                }
            )
            if created:
                # Create profile
                Profile.objects.create(
                    user=user,
                    display_name=f'Demo {user_data["username"].replace("demo_", "").title()}',
                    program='Computer Science',
                    year=3,
                    resume_url=''
                )
                self.stdout.write(f'Created demo user: {user.username}')
        
        self.stdout.write(
            self.style.SUCCESS('Production environment setup completed successfully!')
        )
        self.stdout.write('IMPORTANT: Change default passwords before going live!')
