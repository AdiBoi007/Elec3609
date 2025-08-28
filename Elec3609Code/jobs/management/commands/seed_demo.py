from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from orgs.models import Organization, UserOrganization
from jobs.models import JobPost, Application, Tag, Location
from chat.models import ChatRoom, Message
from datetime import datetime, timedelta
import random

class Command(BaseCommand):
    help = 'Seed demo data for testing the job board application'

    def handle(self, *args, **options):
        self.stdout.write('🌱 Seeding demo data...')
        
        # Get or create users
        student = User.objects.get(username='student')
        poster = User.objects.get(username='poster')
        moderator = User.objects.get(username='moderator')
        
        # Get organizations
        compsoc = Organization.objects.get(name='CompSoc')
        university = Organization.objects.get(name='Test University')
        
        # Create tags
        tags = []
        tag_names = ['Python', 'JavaScript', 'React', 'Django', 'Full Stack', 'Web Development', 'Mobile', 'Data Science']
        for tag_name in tag_names:
            tag, created = Tag.objects.get_or_create(name=tag_name)
            tags.append(tag)
            if created:
                self.stdout.write(f'✅ Created tag: {tag_name}')
        
        # Create locations
        locations = []
        location_data = [
            ('Sydney CBD', -33.8688, 151.2093),
            ('Melbourne CBD', -37.8136, 144.9631),
            ('Brisbane CBD', -27.4698, 153.0251),
            ('Perth CBD', -31.9505, 115.8605),
        ]
        for name, lat, lon in location_data:
            location, created = Location.objects.get_or_create(
                display_name=name,
                defaults={
                    'lat': lat, 
                    'lon': lon,
                    'provider_id': f'seed_{name.lower().replace(" ", "_")}',
                    'raw_json': {
                        'display_name': name,
                        'lat': float(lat),
                        'lon': float(lon),
                        'type': 'city'
                    }
                }
            )
            locations.append(location)
            if created:
                self.stdout.write(f'✅ Created location: {name}')
        
        # Create job posts
        job_titles = [
            'Python Developer Intern',
            'React Frontend Developer',
            'Full Stack Developer',
            'Data Science Assistant',
            'Mobile App Developer',
            'DevOps Engineer',
            'UI/UX Designer',
            'Backend Developer'
        ]
        
        job_descriptions = [
            'Join our team as a Python developer intern. Learn Django, Flask, and modern Python development practices.',
            'Build beautiful user interfaces with React. Experience with TypeScript and modern CSS frameworks preferred.',
            'Full stack development role working with React frontend and Django backend. Great learning opportunity.',
            'Assist with data analysis and machine learning projects. Python and pandas experience required.',
            'Develop mobile applications for iOS and Android. React Native experience preferred.',
            'Help maintain and improve our infrastructure. Docker and AWS experience beneficial.',
            'Create intuitive user experiences. Figma and modern design principles knowledge required.',
            'Build robust backend systems with Django. Database design and API development experience needed.'
        ]
        
        employment_types = ['ft', 'pt', 'casual', 'intern']
        
        jobs = []
        for i, (title, description) in enumerate(zip(job_titles, job_descriptions)):
            job = JobPost.objects.create(
                title=title,
                description=description,
                organization=compsoc if i % 2 == 0 else university,
                poster=poster,
                employment_type=random.choice(employment_types),
                location=random.choice(locations),
                is_active=True,
                created_at=datetime.now() - timedelta(days=random.randint(1, 30))
            )
            
            # Add random tags
            job.tags.set(random.sample(tags, random.randint(2, 4)))
            jobs.append(job)
            self.stdout.write(f'✅ Created job: {title}')
        
        # Create applications
        for job in jobs[:5]:  # Apply to first 5 jobs
            application = Application.objects.create(
                job_post=job,
                applicant=student,
                cover_letter=f'I am very interested in the {job.title} position. I believe my skills and enthusiasm would make me a great fit for your team.',
                created_at=datetime.now() - timedelta(days=random.randint(1, 7))
            )
            self.stdout.write(f'✅ Created application: {student.username} applied to {job.title}')
            
            # Create chat room for some applications
            if random.choice([True, False]):
                chat_room = ChatRoom.objects.create(
                    job_post=job,
                    applicant=student,
                    poster=poster
                )
                self.stdout.write(f'✅ Created chat room for {job.title}')
                
                # Add some sample messages
                sample_messages = [
                    ('Hi! I applied to your job posting and had a few questions about the role.', student),
                    ('Hello! Thanks for your application. What would you like to know?', poster),
                    ('I was wondering about the work schedule and if remote work is possible.', student),
                    ('Great question! We offer flexible hours and hybrid remote work options.', poster),
                ]
                
                for content, sender in sample_messages:
                    Message.objects.create(
                        chat_room=chat_room,
                        sender=sender,
                        content=content,
                        timestamp=datetime.now() - timedelta(hours=random.randint(1, 24))
                    )
                self.stdout.write(f'✅ Added sample messages to chat room')
        
        # Create some bookmarks
        from jobs.models import Bookmark
        for job in random.sample(jobs, 3):
            Bookmark.objects.get_or_create(
                user=student,
                job_post=job
            )
        self.stdout.write(f'✅ Created bookmarks for student')
        
        self.stdout.write('\n🎉 Demo data seeding completed!')
        self.stdout.write('\n📊 Summary:')
        self.stdout.write(f'- {len(jobs)} job posts created')
        self.stdout.write(f'- {Application.objects.count()} applications created')
        self.stdout.write(f'- {ChatRoom.objects.count()} chat rooms created')
        self.stdout.write(f'- {Message.objects.count()} sample messages created')
        self.stdout.write(f'- {Bookmark.objects.count()} bookmarks created')
        self.stdout.write('\n🔑 Test Users:')
        self.stdout.write('- student / student123 (can apply and chat)')
        self.stdout.write('- poster / poster123 (can post jobs and chat)')
        self.stdout.write('- moderator / moderator123 (can moderate)')
        self.stdout.write('\n🚀 Ready for UAT testing!')
