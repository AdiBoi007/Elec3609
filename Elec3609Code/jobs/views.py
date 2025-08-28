"""
Views for jobs app.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.db.models import Q
from .models import JobPost, Application, Bookmark, Tag, Location
from orgs.models import Organization
from .forms import JobPostForm, ApplicationForm
from orgs.models import UserOrganization
from accounts.decorators import login_required_view, require_poster
from accounts.mfa import require_stepup_mfa
from moderation.models import Report
from accounts.roles import is_moderator, is_poster


def landing(request):
    """Landing page for unauthenticated users."""
    if request.user.is_authenticated:
        return redirect('jobs:home')
    return render(request, 'landing.html')


def home(request):
    """Home page - redirects to login if not authenticated, shows jobs if authenticated."""
    if not request.user.is_authenticated:
        return redirect('accounts:login')
    
    # Get filter options for the AJAX interface
    organizations = Organization.objects.all().order_by('name')
    tags = Tag.objects.all().order_by('name')
    locations = Location.objects.all().order_by('display_name')
    
    # Get initial jobs data for React component
    from .models import JobPost
    initial_jobs = JobPost.objects.filter(is_active=True).select_related(
        'organization', 'poster', 'location'
    ).prefetch_related('tags')[:20]  # Limit to first 20 for initial load
    
    # Convert to simple dict for React (avoid serializer complexity)
    import json
    jobs_data = []
    for job in initial_jobs:
        jobs_data.append({
            'id': job.id,
            'title': job.title,
            'description': job.description,
            'employment_type': job.employment_type,
            'is_active': job.is_active,
            'created_at': job.created_at.isoformat() if job.created_at else None,
            'organization': {
                'id': job.organization.id,
                'name': job.organization.name
            } if job.organization else None,
            'poster': {
                'id': job.poster.id,
                'username': job.poster.username
            } if job.poster else None,
            'location': {
                'id': job.location.id,
                'display_name': job.location.display_name
            } if job.location else None,
            'tags': [{'id': tag.id, 'name': tag.name} for tag in job.tags.all()]
        })
    
    context = {
        'organizations': organizations,
        'tags': tags,
        'locations': locations,
        'initial_jobs_json': json.dumps(jobs_data),
    }
    
    return render(request, 'jobs/home.html', context)


def job_detail(request, job_id):
    """Job detail page."""
    job = get_object_or_404(JobPost, id=job_id, is_active=True)
    
    # Check if user has bookmarked this job
    is_bookmarked = False
    if request.user.is_authenticated:
        is_bookmarked = Bookmark.objects.filter(
            user=request.user, 
            job_post=job
        ).exists()
    
    # Check if user has already applied
    has_applied = False
    if request.user.is_authenticated:
        has_applied = Application.objects.filter(
            applicant=request.user,
            job_post=job
        ).exists()
    
    context = {
        'job': job,
        'is_bookmarked': is_bookmarked,
        'has_applied': has_applied,
    }
    
    return render(request, 'jobs/job_detail.html', context)


@require_poster
@require_stepup_mfa()
def post_job(request):
    """Post a new job."""
    if request.method == 'POST':
        form = JobPostForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.poster = request.user
            
            # Check if user can post for this organization
            try:
                membership = UserOrganization.objects.get(
                    user=request.user,
                    organization=job.organization
                )
                if not membership.can_post_jobs:
                    messages.error(request, 'You do not have permission to post jobs for this organization.')
                    return render(request, 'jobs/post_job.html', {'form': form})
            except UserOrganization.DoesNotExist:
                messages.error(request, 'You must be a member of the organization to post jobs.')
                return render(request, 'jobs/post_job.html', {'form': form})
            
            job.save()
            form.save_m2m()  # Save many-to-many relationships (tags)
            
            messages.success(request, 'Job posted successfully!')
            return redirect('job_detail', job_id=job.id)
    else:
        form = JobPostForm()
    
    return render(request, 'jobs/post_job.html', {'form': form})


@require_poster
@require_stepup_mfa()
def edit_job(request, job_id):
    """Edit an existing job."""
    job = get_object_or_404(JobPost, id=job_id)
    
    # Check permissions
    if not job.can_edit(request.user):
        messages.error(request, 'You do not have permission to edit this job.')
        return redirect('job_detail', job_id=job.id)
    
    if request.method == 'POST':
        form = JobPostForm(request.POST, instance=job)
        if form.is_valid():
            form.save()
            messages.success(request, 'Job updated successfully!')
            return redirect('job_detail', job_id=job.id)
    else:
        form = JobPostForm(instance=job)
    
    return render(request, 'jobs/edit_job.html', {'form': form, 'job': job})


@require_poster
@require_stepup_mfa()
def delete_job(request, job_id):
    """Delete a job."""
    job = get_object_or_404(JobPost, id=job_id)
    
    # Check permissions
    if not job.can_edit(request.user):
        messages.error(request, 'You do not have permission to delete this job.')
        return redirect('job_detail', job_id=job.id)
    
    if request.method == 'POST':
        job.delete()
        messages.success(request, 'Job deleted successfully!')
        return redirect('home')
    
    return render(request, 'jobs/delete_job.html', {'job': job})


@login_required_view
def my_area(request):
    """User's personal area with interactive map and quick actions."""
    user = request.user
    
    # Get user's job-related data for the map
    my_applications = Application.objects.filter(
        applicant=user
    ).select_related('job_post', 'job_post__organization', 'job_post__location').order_by('-created_at')
    
    my_jobs = JobPost.objects.filter(
        poster=user
    ).select_related('organization', 'location').order_by('-created_at')
    
    my_bookmarks = Bookmark.objects.filter(
        user=user
    ).select_related('job_post', 'job_post__organization', 'job_post__location').order_by('-created_at')
    
    # Prepare map data
    map_data = {
        'applications': [],
        'posts': [],
        'bookmarks': []
    }
    
    # Add applications with locations
    for app in my_applications:
        if app.job_post.location:
            map_data['applications'].append({
                'title': app.job_post.title,
                'organization': app.job_post.organization.name if app.job_post.organization else 'Unknown',
                'location': [app.job_post.location.lat, app.job_post.location.lon],
                'type': 'application',
                'description': f'Applied on {app.created_at.strftime("%b %d, %Y")}',
                'status': app.get_status_display()
            })
    
    # Add posted jobs with locations
    for job in my_jobs:
        if job.location:
            map_data['posts'].append({
                'title': job.title,
                'organization': job.organization.name if job.organization else 'Unknown',
                'location': [job.location.lat, job.location.lon],
                'type': 'post',
                'description': f'Posted on {job.created_at.strftime("%b %d, %Y")}',
                'status': 'Active' if job.is_active else 'Inactive'
            })
    
    # Add bookmarks with locations
    for bookmark in my_bookmarks:
        if bookmark.job_post.location:
            map_data['bookmarks'].append({
                'title': bookmark.job_post.title,
                'organization': bookmark.job_post.organization.name if bookmark.job_post.organization else 'Unknown',
                'location': [bookmark.job_post.location.lat, bookmark.job_post.location.lon],
                'type': 'bookmark',
                'description': f'Bookmarked on {bookmark.created_at.strftime("%b %d, %Y")}',
                'status': 'Bookmarked'
            })
    
    context = {
        'map_data': map_data,
        'total_applications': my_applications.count(),
        'total_jobs': my_jobs.count(),
        'total_bookmarks': my_bookmarks.count(),
        'recent_applications': my_applications[:3],
        'recent_jobs': my_jobs[:3],
        'recent_bookmarks': my_bookmarks[:3],
    }
    
    return render(request, 'jobs/my_area.html', context)


@login_required_view
def my_posts(request):
    """User's posted jobs."""
    jobs = JobPost.objects.filter(poster=request.user).order_by('-created_at')
    return render(request, 'jobs/my_posts.html', {'jobs': jobs})


@login_required_view
def my_applications(request):
    """User's job applications."""
    applications = Application.objects.filter(applicant=request.user).select_related(
        'job_post', 'job_post__organization'
    ).order_by('-created_at')
    return render(request, 'jobs/my_applications.html', {'applications': applications})


@login_required_view
def my_bookmarks(request):
    """User's bookmarked jobs."""
    bookmarks = Bookmark.objects.filter(user=request.user).select_related(
        'job_post', 'job_post__organization'
    ).order_by('-created_at')
    return render(request, 'jobs/my_bookmarks.html', {'bookmarks': bookmarks})


@login_required_view
def dashboard(request):
    """Role-based dashboard view."""
    user = request.user
    
    if is_moderator(user):
        # Moderator dashboard
        from moderation.models import Report
        recent_reports = Report.objects.filter(status='open').select_related(
            'job_post', 'reporter'
        ).order_by('-created_at')[:5]
        
        context = {
            'user_type': 'moderator',
            'recent_reports': recent_reports,
            'total_open_reports': Report.objects.filter(status='open').count(),
            'total_pending_jobs': JobPost.objects.filter(is_active=False).count(),
        }
        return render(request, 'jobs/dashboard_moderator.html', context)
    
    elif is_poster(user):
        # Poster dashboard
        user_orgs = UserOrganization.objects.filter(user=user, role__in=['owner', 'poster'])
        organizations = [uo.organization for uo in user_orgs]
        
        my_jobs = JobPost.objects.filter(
            poster=user
        ).select_related('organization').order_by('-created_at')
        
        my_applications = Application.objects.filter(
            job_post__poster=user
        ).select_related('applicant', 'job_post').order_by('-created_at')
        
        context = {
            'user_type': 'poster',
            'my_jobs': my_jobs,
            'my_applications': my_applications,
            'organizations': organizations,
            'total_jobs': my_jobs.count(),
            'total_applications': my_applications.count(),
        }
        return render(request, 'jobs/dashboard_poster.html', context)
    
    else:
        # Student dashboard
        my_applications = Application.objects.filter(
            applicant=user
        ).select_related('job_post', 'job_post__organization').order_by('-created_at')
        
        my_bookmarks = Bookmark.objects.filter(
            user=user
        ).select_related('job_post', 'job_post__organization').order_by('-created_at')
        
        # Job recommendation system
        recommended_jobs = get_recommended_jobs(user)
        
        context = {
            'user_type': 'student',
            'my_applications': my_applications,
            'my_bookmarks': my_bookmarks,
            'recommended_jobs': recommended_jobs,
            'total_applications': my_applications.count(),
            'total_bookmarks': my_bookmarks.count(),
        }
        return render(request, 'jobs/dashboard_student.html', context)

def get_recommended_jobs(user):
    """Get job recommendations based on user preferences and history."""
    try:
        # Get user's preferred tags from applications and bookmarks
        applied_tags = set()
        bookmarked_tags = set()
        
        # Tags from applied jobs
        for app in Application.objects.filter(applicant=user).select_related('job_post'):
            if app.job_post.tags.exists():
                applied_tags.update(app.job_post.tags.values_list('name', flat=True))
        
        # Tags from bookmarked jobs
        for bookmark in Bookmark.objects.filter(user=user).select_related('job_post'):
            if bookmark.job_post.tags.exists():
                bookmarked_tags.update(bookmark.job_post.tags.values_list('name', flat=True))
        
        # Combine and prioritize tags
        preferred_tags = list(applied_tags | bookmarked_tags)
        
        if preferred_tags:
            # Find jobs with similar tags that user hasn't applied to
            recommended = JobPost.objects.filter(
                is_active=True,
                tags__name__in=preferred_tags
            ).exclude(
                applications__applicant=user
            ).exclude(
                bookmarks__user=user
            ).distinct().order_by('-created_at')[:6]
            
            return recommended
        
        # Fallback: recent active jobs
        return JobPost.objects.filter(is_active=True).exclude(
            applications__applicant=user
        ).order_by('-created_at')[:6]
        
    except Exception as e:
        print(f"Error getting job recommendations: {e}")
        # Fallback: recent active jobs
        return JobPost.objects.filter(is_active=True).order_by('-created_at')[:6]
