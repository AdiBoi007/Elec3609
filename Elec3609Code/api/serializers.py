"""
DRF serializers for Campus Jobs Board API.
"""
from rest_framework import serializers
from django.contrib.auth.models import User
from accounts.models import Profile
from orgs.models import Organization
from jobs.models import JobPost, Application, Bookmark, Tag, Location
from moderation.models import Report


class UserSerializer(serializers.ModelSerializer):
    """User serializer for basic user info."""
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']


class ProfileSerializer(serializers.ModelSerializer):
    """Profile serializer."""
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Profile
        fields = ['id', 'user', 'display_name', 'program', 'year', 'resume_url']


class OrganizationSerializer(serializers.ModelSerializer):
    """Organization serializer."""
    class Meta:
        model = Organization
        fields = ['id', 'name', 'website']


class TagSerializer(serializers.ModelSerializer):
    """Tag serializer."""
    class Meta:
        model = Tag
        fields = ['id', 'name']


class LocationSerializer(serializers.ModelSerializer):
    """Location serializer."""
    class Meta:
        model = Location
        fields = ['id', 'display_name', 'lat', 'lon', 'provider_id']


class JobPostSerializer(serializers.ModelSerializer):
    """Job post serializer."""
    organization = OrganizationSerializer(read_only=True)
    poster = UserSerializer(read_only=True)
    location = LocationSerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    organization_id = serializers.IntegerField(write_only=True)
    tag_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False
    )
    
    class Meta:
        model = JobPost
        fields = [
            'id', 'organization', 'poster', 'location', 'title', 'description',
            'employment_type', 'is_active', 'created_at', 'updated_at', 'tags',
            'organization_id', 'tag_ids', 'location_id'
        ]
        read_only_fields = ['id', 'poster', 'created_at', 'updated_at', 'is_active']
    
    def create(self, validated_data):
        tag_ids = validated_data.pop('tag_ids', [])
        validated_data['poster'] = self.context['request'].user
        
        job = JobPost.objects.create(**validated_data)
        
        # Add tags
        if tag_ids:
            tags = Tag.objects.filter(id__in=tag_ids)
            job.tags.set(tags)
        
        return job
    
    def update(self, instance, validated_data):
        tag_ids = validated_data.pop('tag_ids', None)
        
        # Update basic fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        # Update tags if provided
        if tag_ids is not None:
            tags = Tag.objects.filter(id__in=tag_ids)
            instance.tags.set(tags)
        
        return instance


class ApplicationSerializer(serializers.ModelSerializer):
    """Job application serializer."""
    applicant = UserSerializer(read_only=True)
    job_post = JobPostSerializer(read_only=True)
    job_post_id = serializers.IntegerField(write_only=True)
    
    class Meta:
        model = Application
        fields = [
            'id', 'job_post', 'applicant', 'cover_letter', 'resume_url',
            'status', 'created_at', 'job_post_id'
        ]
        read_only_fields = ['id', 'applicant', 'status', 'created_at']
    
    def create(self, validated_data):
        validated_data['applicant'] = self.context['request'].user
        return Application.objects.create(**validated_data)
    
    def validate(self, data):
        """Validate that user hasn't already applied to this job."""
        user = self.context['request'].user
        job_post_id = data.get('job_post_id')
        
        if Application.objects.filter(
            applicant=user,
            job_post_id=job_post_id
        ).exists():
            raise serializers.ValidationError(
                'You have already applied to this job.'
            )
        
        return data


class BookmarkSerializer(serializers.ModelSerializer):
    """Bookmark serializer."""
    user = UserSerializer(read_only=True)
    job_post = JobPostSerializer(read_only=True)
    
    class Meta:
        model = Bookmark
        fields = ['id', 'user', 'job_post', 'created_at']
        read_only_fields = ['id', 'user', 'created_at']


class ReportSerializer(serializers.ModelSerializer):
    """Report serializer."""
    reporter = UserSerializer(read_only=True)
    job_post = JobPostSerializer(read_only=True)
    job_post_id = serializers.IntegerField(write_only=True)
    
    class Meta:
        model = Report
        fields = [
            'id', 'reporter', 'job_post', 'reason', 'status', 'created_at',
            'job_post_id'
        ]
        read_only_fields = ['id', 'reporter', 'status', 'created_at']
    
    def create(self, validated_data):
        validated_data['reporter'] = self.context['request'].user
        return Report.objects.create(**validated_data)


class LocationLookupSerializer(serializers.Serializer):
    """Serializer for location lookup results."""
    display_name = serializers.CharField()
    lat = serializers.DecimalField(max_digits=9, decimal_places=6)
    lon = serializers.DecimalField(max_digits=9, decimal_places=6)
    provider_id = serializers.CharField()
    raw_json = serializers.JSONField()


class LocationSelectSerializer(serializers.ModelSerializer):
    """Serializer for selecting and storing a location."""
    class Meta:
        model = Location
        fields = ['display_name', 'lat', 'lon', 'provider_id', 'raw_json']
    
    def validate_display_name(self, value):
        """Validate display name length."""
        if len(value) > 120:
            raise serializers.ValidationError('Display name must be 120 characters or less.')
        return value
    
    def validate_lat(self, value):
        """Validate latitude range."""
        if value < -90 or value > 90:
            raise serializers.ValidationError('Latitude must be between -90 and 90.')
        return value
    
    def validate_lon(self, value):
        """Validate longitude range."""
        if value < -180 or value > 180:
            raise serializers.ValidationError('Longitude must be between -180 and 180.')
        return value


class ProfileUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating user profile."""
    class Meta:
        model = Profile
        fields = ['display_name', 'program', 'year', 'resume_url']
    
    def validate_display_name(self, value):
        """Validate display name."""
        if len(value.strip()) < 2:
            raise serializers.ValidationError('Display name must be at least 2 characters long.')
        if len(value) > 80:
            raise serializers.ValidationError('Display name must be 80 characters or less.')
        return value.strip()
    
    def validate_program(self, value):
        """Validate program."""
        if len(value.strip()) < 2:
            raise serializers.ValidationError('Program must be at least 2 characters long.')
        if len(value) > 80:
            raise serializers.ValidationError('Program must be 80 characters or less.')
        return value.strip()
    
    def validate_year(self, value):
        """Validate year."""
        if value < 1 or value > 10:
            raise serializers.ValidationError('Year must be between 1 and 10.')
        return value
    
    def validate_resume_url(self, value):
        """Validate resume URL."""
        if value and len(value) > 255:
            raise serializers.ValidationError('Resume URL must be 255 characters or less.')
        if value and not value.startswith(('http://', 'https://')):
            raise serializers.ValidationError('Resume URL must start with http:// or https://')
        return value
