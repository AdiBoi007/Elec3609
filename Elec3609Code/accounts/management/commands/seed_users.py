from django.core.management.base import BaseCommand
from django.contrib.auth.models import User, Group
from orgs.models import Organization, UserOrganization

class Command(BaseCommand):
    def handle(self, *args, **kwargs):
        Group.objects.get_or_create(name="moderator")
        
        student, _ = User.objects.get_or_create(
            username="student", 
            defaults={"email":"student@uni.edu"}
        )
        student.set_password("Student!123")
        student.is_active = True
        student.save()

        poster, _ = User.objects.get_or_create(
            username="poster", 
            defaults={"email":"poster@uni.edu"}
        )
        poster.set_password("Poster!123")
        poster.is_active = True
        poster.save()
        
        org, _ = Organization.objects.get_or_create(name="CompSoc")
        UserOrganization.objects.get_or_create(user=poster, organization=org, role="poster")

        mod, _ = User.objects.get_or_create(
            username="moderator", 
            defaults={"email":"mod@uni.edu"}
        )
        mod.set_password("Moderator!123")
        mod.is_active = True
        mod.save()
        mod.groups.add(Group.objects.get(name="moderator"))
        
        self.stdout.write(self.style.SUCCESS("Seeded student/poster/moderator."))
