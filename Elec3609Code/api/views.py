"""
DRF views for Campus Jobs Board API.
"""
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.contrib.auth.models import User
from django.db.models import Q
from django.core.cache import cache
from django.conf import settings
from django.core.paginator import Paginator
import requests
import json

from .serializers import (
    JobPostSerializer, ApplicationSerializer, BookmarkSerializer,
    ReportSerializer, LocationLookupSerializer, LocationSelectSerializer,
    ProfileUpdateSerializer, TagSerializer
)
from accounts.models import Profile
from accounts.roles import is_poster, is_moderator
from accounts.mfa import require_stepup_mfa
from jobs.models import JobPost, Application, Bookmark, Location, Tag
from moderation.models import Report
from orgs.models import UserOrganization, Organization


class IsOwnerOrReadOnly(permissions.BasePermission):
    """Custom permission to only allow owners of an object to edit it."""
    
    def has_object_permission(self, request, view, obj):
        # Read permissions are allowed for any request
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Write permissions are only allowed to the owner
        if hasattr(obj, 'poster'):
            return obj.poster == request.user
        elif hasattr(obj, 'applicant'):
            return obj.applicant == request.user
        elif hasattr(obj, 'user'):
            return obj.user == request.user
        elif hasattr(obj, 'reporter'):
            return obj.reporter == request.user
        
        return False


class CanPostJobs(permissions.BasePermission):
    """Permission to check if user can post jobs for an organization."""
    
    def has_permission(self, request, view):
        if request.method == 'POST':
            # Check if user is authenticated and has organization membership
            if not request.user.is_authenticated:
                return False
            
            # Superusers can post for any organization
            if request.user.is_superuser:
                return True
            
            # Check if user has organization membership with posting rights
            org_id = request.data.get('organization_id')
            if org_id:
                return UserOrganization.objects.filter(
                    user=request.user,
                    organization_id=org_id,
                    role__in=['owner', 'poster']
                ).exists()
        
        return True


class JobPostViewSet(viewsets.ModelViewSet):
    """ViewSet for job posts."""
    queryset = JobPost.objects.filter(is_active=True).select_related(
        'organization', 'poster', 'location'
    ).prefetch_related('tags')
    serializer_class = JobPostSerializer
    permission_classes = [IsAuthenticated, CanPostJobs, IsOwnerOrReadOnly]
    pagination_class = None  # We'll handle pagination manually for better control
    
    def get_queryset(self):
        """Filter queryset based on query parameters with enhanced filtering."""
        queryset = super().get_queryset()
        
        # Apply filters
        query = self.request.query_params.get('q', None)
        tag = self.request.query_params.get('tag', None)
        org = self.request.query_params.get('org', None)
        job_type = self.request.query_params.get('type', None)
        location = self.request.query_params.get('loc', None)
        
        if query:
            queryset = queryset.filter(
                Q(title__icontains=query) |
                Q(description__icontains=query) |
                Q(organization__name__icontains=query) |
                Q(tags__name__icontains=query)
            ).distinct()
        
        if tag:
            queryset = queryset.filter(tags__name__iexact=tag)
        
        if org:
            queryset = queryset.filter(organization__name__icontains=org)
        
        if job_type:
            queryset = queryset.filter(employment_type__iexact=job_type)
        
        if location:
            try:
                location_id = int(location)
                queryset = queryset.filter(location_id=location_id)
            except (ValueError, TypeError):
                # Invalid location ID, return empty queryset
                return JobPost.objects.none()
        
        return queryset.order_by('-created_at')
    
    def list(self, request, *args, **kwargs):
        """Enhanced list with pagination and metadata."""
        queryset = self.get_queryset()
        
        # Get total count before pagination
        total_count = queryset.count()
        
        # Manual pagination
        page_size = 10  # Jobs per page
        page_number = request.query_params.get('page', 1)
        
        try:
            page_number = int(page_number)
        except (ValueError, TypeError):
            page_number = 1
        
        start = (page_number - 1) * page_size
        end = start + page_size
        
        # Apply pagination
        paginated_queryset = queryset[start:end]
        serializer = self.get_serializer(paginated_queryset, many=True)
        
        total_pages = (total_count + page_size - 1) // page_size
        
        response_data = {
            'results': serializer.data,
            'count': total_count,
            'next': page_number + 1 if page_number < total_pages else None,
            'previous': page_number - 1 if page_number > 1 else None,
            'total_pages': total_pages,
            'current_page': page_number,
            'page_size': page_size,
            'filters_applied': {
                'q': request.query_params.get('q', ''),
                'tag': request.query_params.get('tag', ''),
                'org': request.query_params.get('org', ''),
                'type': request.query_params.get('type', ''),
                'loc': request.query_params.get('loc', '')
            }
        }
        
        return Response(response_data)
    
    def perform_create(self, serializer):
        """Set the poster when creating a job."""
        serializer.save(poster=self.request.user)
    
    @action(detail=True, methods=['post'])
    def apply(self, request, pk=None):
        """Apply to a job."""
        job = self.get_object()
        
        # Check if user has already applied
        if Application.objects.filter(
            applicant=request.user,
            job_post=job
        ).exists():
            return Response(
                {'error': 'You have already applied to this job.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer = ApplicationSerializer(
            data={'job_post_id': job.id},
            context={'request': request}
        )
        
        if serializer.is_valid():
            serializer.save(applicant=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post', 'delete'])
    def bookmark(self, request, pk=None):
        """Bookmark or unbookmark a job."""
        job = self.get_object()
        
        if request.method == 'POST':
            # Create bookmark
            bookmark, created = Bookmark.objects.get_or_create(
                user=request.user,
                job_post=job
            )
            
            if created:
                return Response(
                    {'message': 'Job bookmarked successfully.'},
                    status=status.HTTP_201_CREATED
                )
            else:
                return Response(
                    {'message': 'Job already bookmarked.'},
                    status=status.HTTP_200_OK
                )
        
        elif request.method == 'DELETE':
            # Remove bookmark
            try:
                bookmark = Bookmark.objects.get(
                    user=request.user,
                    job_post=job
                )
                bookmark.delete()
                return Response(
                    {'message': 'Bookmark removed successfully.'},
                    status=status.HTTP_200_OK
                )
            except Bookmark.DoesNotExist:
                return Response(
                    {'error': 'Bookmark not found.'},
                    status=status.HTTP_404_NOT_FOUND
                )
    
    @action(detail=True, methods=['post'])
    def report(self, request, pk=None):
        """Report a job."""
        job = self.get_object()
        
        serializer = ReportSerializer(
            data={'job_post_id': job.id},
            context={'request': request}
        )
        
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ApplicationViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for job applications."""
    serializer_class = ApplicationSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Return only the current user's applications."""
        return Application.objects.filter(
            applicant=self.request.user
        ).select_related('job_post', 'job_post__organization').order_by('-created_at')


class LocationViewSet(viewsets.ViewSet):
    """ViewSet for location operations."""
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def lookup(self, request):
        """Look up locations using external API."""
        query = request.query_params.get('q', '')
        
        if not query or len(query) < 3:
            return Response(
                {'error': 'Query must be at least 3 characters long.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check cache first
        cache_key = f'location_lookup_{query.lower()}'
        cached_results = cache.get(cache_key)
        
        if cached_results:
            return Response(cached_results)
        
        # Call external API
        try:
            if settings.GEO_API_PROVIDER == 'nominatim':
                results = self._lookup_nominatim(query)
            else:
                results = self._lookup_geoapify(query)
            
            # Cache results for 1 hour
            cache.set(cache_key, results, 3600)
            
            return Response(results)
            
        except Exception as e:
            return Response(
                {'error': f'Location lookup failed: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=False, methods=['post'])
    def select(self, request):
        """Store a selected location."""
        serializer = LocationSelectSerializer(data=request.data)
        
        if serializer.is_valid():
            location = serializer.save()
            return Response(
                {'id': location.id, 'display_name': location.display_name},
                status=status.HTTP_201_CREATED
            )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def _lookup_nominatim(self, query):
        """Look up locations using Nominatim API."""
        url = 'https://nominatim.openstreetmap.org/search'
        params = {
            'q': query,
            'format': 'json',
            'limit': 5,
            'addressdetails': 1
        }
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        results = []
        for item in response.json():
            results.append({
                'display_name': item['display_name'],
                'lat': float(item['lat']),
                'lon': float(item['lon']),
                'provider_id': item['place_id'],
                'raw_json': item
            })
        
        return results
    
    def _lookup_geoapify(self, query):
        """Look up locations using Geoapify API."""
        if not settings.GEO_API_KEY:
            raise Exception('Geoapify API key not configured')
        
        url = 'https://api.geoapify.com/v1/geocode/search'
        params = {
            'text': query,
            'limit': 5,
            'apiKey': settings.GEO_API_KEY
        }
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        results = []
        
        for feature in data.get('features', []):
            props = feature['properties']
            results.append({
                'display_name': props.get('formatted', props.get('name', 'Unknown')),
                'lat': float(feature['geometry']['coordinates'][1]),
                'lon': float(feature['geometry']['coordinates'][0]),
                'provider_id': feature['id'],
                'raw_json': feature
            })
        
        return results


class ProfileViewSet(viewsets.GenericViewSet):
    """ViewSet for profile operations."""
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['put'])
    def update_profile(self, request):
        """Update user profile."""
        try:
            profile = request.user.profile
        except Profile.DoesNotExist:
            profile = Profile.objects.create(
                user=request.user,
                display_name=request.user.username,
                program='',
                year=1
            )
        
        serializer = ProfileUpdateSerializer(
            profile,
            data=request.data,
            partial=True
        )
        
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
