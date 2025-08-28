"""
Views for chat app.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q
from .models import ChatRoom, Message, ChatNotification
from jobs.models import JobPost, Application
from accounts.decorators import login_required_view
from accounts.roles import is_poster


@login_required_view
def chat_list(request):
    """Show list of user's chat rooms."""
    user = request.user
    
    # Get chat rooms where user is either applicant or poster
    chat_rooms = ChatRoom.objects.filter(
        Q(applicant=user) | Q(poster=user)
    ).select_related(
        'job_post', 'job_post__organization', 'applicant', 'poster'
    ).prefetch_related('messages').order_by('-created_at')
    
    # Add unread count for each chat room
    for chat_room in chat_rooms:
        chat_room.unread_count = chat_room.messages.exclude(
            sender=user
        ).filter(
            is_read=False
        ).count()
    
    context = {
        'chat_rooms': chat_rooms,
        'total_unread': sum(chat_room.unread_count for chat_room in chat_rooms)
    }
    
    return render(request, 'chat/chat_list.html', context)


@login_required_view
def chat_room(request, chat_room_id):
    """Show individual chat room."""
    chat_room = get_object_or_404(ChatRoom, id=chat_room_id)
    user = request.user
    
    # Check if user has access to this chat room
    if user not in [chat_room.applicant, chat_room.poster]:
        messages.error(request, "You don't have access to this chat room.")
        return redirect('chat:chat_list')
    
    # Get messages
    messages_list = chat_room.messages.select_related('sender').order_by('timestamp')
    
    # Mark messages as read
    chat_room.messages.exclude(
        sender=user
    ).filter(
        is_read=False
    ).update(is_read=True)
    
    # Get other participant
    other_user = chat_room.poster if user == chat_room.applicant else chat_room.applicant
    
    context = {
        'chat_room': chat_room,
        'messages': messages_list,
        'other_user': other_user,
        'job_post': chat_room.job_post
    }
    
    return render(request, 'chat/chat_room.html', context)


@login_required_view
def start_chat(request, job_id, applicant_id):
    """Start a new chat room between poster and applicant."""
    job_post = get_object_or_404(JobPost, id=job_id)
    user = request.user
    
    # Check if user is the poster
    if not is_poster(user) or job_post.poster != user:
        messages.error(request, "Only job posters can start chats.")
        return redirect('jobs:job_detail', job_id=job_id)
    
    # Check if applicant has applied
    try:
        application = Application.objects.get(
            job_post=job_post,
            applicant_id=applicant_id
        )
    except Application.DoesNotExist:
        messages.error(request, "Applicant has not applied to this job.")
        return redirect('jobs:job_detail', job_id=job_id)
    
    # Check if chat room already exists
    chat_room, created = ChatRoom.objects.get_or_create(
        job_post=job_post,
        applicant_id=applicant_id,
        poster=user
    )
    
    if created:
        messages.success(request, f"Chat started with {application.applicant.username}")
    else:
        messages.info(request, f"Chat already exists with {application.applicant.username}")
    
    return redirect('chat:chat_room', chat_room_id=chat_room.id)


@login_required_view
def get_messages(request, chat_room_id):
    """API endpoint to get messages for a chat room."""
    chat_room = get_object_or_404(ChatRoom, id=chat_room_id)
    user = request.user
    
    # Check access
    if user not in [chat_room.applicant, chat_room.poster]:
        return JsonResponse({'error': 'Access denied'}, status=403)
    
    # Get messages
    messages_list = chat_room.messages.select_related('sender').order_by('timestamp')
    
    messages_data = []
    for message in messages_list:
        messages_data.append({
            'id': message.id,
            'content': message.content,
            'sender': message.sender.username,
            'timestamp': message.timestamp.isoformat(),
            'is_read': message.is_read
        })
    
    return JsonResponse({'messages': messages_data})


@login_required_view
def mark_as_read(request, chat_room_id):
    """API endpoint to mark messages as read."""
    chat_room = get_object_or_404(ChatRoom, id=chat_room_id)
    user = request.user
    
    # Check access
    if user not in [chat_room.applicant, chat_room.poster]:
        return JsonResponse({'error': 'Access denied'}, status=403)
    
    # Mark messages as read
    updated = chat_room.messages.exclude(
        sender=user
    ).filter(
        is_read=False
    ).update(is_read=True)
    
    return JsonResponse({
        'updated': updated,
        'message': f'Marked {updated} messages as read'
    })
