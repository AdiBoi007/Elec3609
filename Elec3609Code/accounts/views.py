"""
Views for accounts app.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm
from django.utils import timezone
from django.urls import reverse
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from .models import Profile, MfaChallenge
from .forms import ProfileForm
import secrets


def register(request):
    """User registration view."""
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            
            # Create profile
            Profile.objects.create(
                user=user,
                display_name=user.username,
                program='',
                year=1
            )
            
            # Log user in
            login(request, user)
            messages.success(request, 'Account created successfully!')
            return redirect('jobs:home')
    else:
        form = UserCreationForm()
    
    return render(request, 'accounts/register.html', {'form': form})


@login_required
def profile_edit(request):
    """Edit user profile."""
    try:
        profile = request.user.profile
    except Profile.DoesNotExist:
        profile = Profile.objects.create(
            user=request.user,
            display_name=request.user.username,
            program='',
            year=1
        )
    
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('my_area')
    else:
        form = ProfileForm(instance=profile)
    
    return render(request, 'accounts/profile_edit.html', {'form': form})


@login_required
def mfa_verify(request):
    """MFA verification view."""
    if request.method == 'POST':
        code = request.POST.get('code')
        if not code:
            messages.error(request, 'Please enter the verification code.')
            return render(request, 'accounts/mfa_verify.html')
        
        # Find active challenge for user
        try:
            challenge = MfaChallenge.objects.filter(
                user=request.user,
                consumed=False,
                expires_at__gt=timezone.now()
            ).latest('created_at')
            
            if challenge.is_valid(code):
                challenge.consume()
                request.session['mfa_verified_at'] = timezone.now().isoformat()
                
                # Redirect to intended page
                next_url = request.GET.get('next', 'jobs:home')
                messages.success(request, 'MFA verification successful!')
                return redirect(next_url)
            else:
                messages.error(request, 'Invalid or expired verification code.')
        except MfaChallenge.DoesNotExist:
            messages.error(request, 'No active verification code found.')
    
    return render(request, 'accounts/mfa_verify.html')


@login_required
def mfa_send(request):
    """Send MFA code via email."""
    if request.method == 'POST':
        # Generate 6-digit code
        code = ''.join(secrets.choice('0123456789') for _ in range(6))
        
        # Create MFA challenge
        challenge = MfaChallenge.create_challenge(request.user, code)
        
        # Send email (console backend in development)
        from django.core.mail import send_mail
        from django.conf import settings
        
        subject = 'MFA Verification Code - Campus Jobs Board'
        message = f'''
        Your MFA verification code is: {code}
        
        This code will expire in 10 minutes.
        If you didn't request this code, please ignore this email.
        '''
        
        try:
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL or 'noreply@campusjobs.com',
                [request.user.email],
                fail_silently=False,
            )
            messages.success(request, 'Verification code sent to your email!')
        except Exception as e:
            messages.error(request, f'Failed to send verification code: {str(e)}')
        
        return redirect('mfa_verify')
    
    return redirect('mfa_verify')


@login_required
@require_http_methods(['POST'])
def check_mfa_status(request):
    """Check if user has valid MFA session."""
    mfa_verified_at = request.session.get('mfa_verified_at')
    if mfa_verified_at:
        try:
            verified_time = timezone.datetime.fromisoformat(mfa_verified_at.replace('Z', '+00:00'))
            timeout_minutes = 10
            is_valid = (timezone.now() - verified_time).total_seconds() < timeout_minutes * 60
            
            return JsonResponse({
                'mfa_verified': is_valid,
                'expires_in': max(0, timeout_minutes * 60 - (timezone.now() - verified_time).total_seconds())
            })
        except (ValueError, TypeError):
            pass
    
    return JsonResponse({'mfa_verified': False})
