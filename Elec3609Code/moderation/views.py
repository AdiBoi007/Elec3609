"""
Views for moderation app.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import JsonResponse
from django.core.paginator import Paginator
from .models import Report
from jobs.models import JobPost
from accounts.decorators import require_moderator
from accounts.mfa import require_stepup_mfa


def is_moderator(user):
    """Check if user is a moderator."""
    return user.is_staff or user.is_superuser


@require_moderator
@require_stepup_mfa()
def report_list(request):
    """List all reports."""
    reports = Report.objects.all().select_related(
        'reporter', 'job_post', 'resolved_by'
    ).order_by('-created_at')
    
    # Filter by status
    status = request.GET.get('status', '')
    if status:
        reports = reports.filter(status=status)
    
    # Pagination
    paginator = Paginator(reports, 20)
    page = request.GET.get('page', 1)
    reports_page = paginator.get_page(page)
    
    context = {
        'reports': reports_page,
        'status_filter': status,
    }
    
    return render(request, 'moderation/report_list.html', context)


@require_moderator
@require_stepup_mfa()
def report_detail(request, report_id):
    """View report details."""
    report = get_object_or_404(Report, id=report_id)
    
    context = {
        'report': report,
    }
    
    return render(request, 'moderation/report_detail.html', context)


@require_moderator
@require_stepup_mfa()
def resolve_report(request, report_id):
    """Resolve a report."""
    report = get_object_or_404(Report, id=report_id)
    
    if request.method == 'POST':
        notes = request.POST.get('notes', '')
        report.resolve(request.user, notes)
        messages.success(request, 'Report resolved successfully.')
        return redirect('moderation:report_list')
    
    return redirect('moderation:report_detail', report_id=report_id)


@require_moderator
@require_stepup_mfa()
def toggle_job_visibility(request, job_id):
    """Toggle job visibility (hide/show)."""
    job = get_object_or_404(JobPost, id=job_id)
    
    if request.method == 'POST':
        job.is_active = not job.is_active
        job.save()
        
        action = 'hidden' if not job.is_active else 'shown'
        messages.success(request, f'Job {action} successfully.')
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'is_active': job.is_active,
                'message': f'Job {action} successfully.'
            })
        
        return redirect('moderation:report_list')
    
    return redirect('moderation:report_list')


@require_moderator
@require_stepup_mfa()
def bulk_moderate_jobs(request):
    """Bulk moderate multiple jobs."""
    if request.method == 'POST':
        job_ids = request.POST.getlist('job_ids')
        action = request.POST.get('action')
        
        if not job_ids:
            messages.error(request, 'No jobs selected.')
            return redirect('moderation:report_list')
        
        jobs = JobPost.objects.filter(id__in=job_ids)
        count = 0
        
        for job in jobs:
            if action == 'approve':
                job.is_active = True
                job.save()
                count += 1
            elif action == 'hide':
                job.is_active = False
                job.save()
                count += 1
        
        action_text = 'approved' if action == 'approve' else 'hidden'
        messages.success(request, f'{count} jobs {action_text} successfully.')
        
    return redirect('moderation:report_list')

@require_moderator
@require_stepup_mfa()
def approve_job(request, job_id):
    """Approve a pending job."""
    job = get_object_or_404(JobPost, id=job_id)
    
    if request.method == 'POST':
        job.is_active = True
        job.save()
        
        messages.success(request, f'Job "{job.title}" approved successfully.')
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'message': 'Job approved successfully.'
            })
        
        return redirect('moderation:report_list')
    
    return redirect('moderation:report_list')

@require_moderator
@require_stepup_mfa()
def reject_job(request, job_id):
    """Reject a pending job."""
    job = get_object_or_404(JobPost, id=job_id)
    
    if request.method == 'POST':
        reason = request.POST.get('reason', '')
        job.is_active = False
        job.save()
        
        # Log the rejection
        messages.success(request, f'Job "{job.title}" rejected successfully.')
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'message': 'Job rejected successfully.'
            })
        
        return redirect('moderation:report_list')
    
    return redirect('moderation:report_list')
