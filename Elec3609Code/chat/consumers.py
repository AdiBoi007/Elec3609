import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth.models import AnonymousUser
from .models import ChatRoom, Message, ChatNotification
from jobs.models import Application

class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        """Handle WebSocket connection."""
        self.chat_room_id = self.scope['url_route']['kwargs']['chat_room_id']
        self.room_group_name = f'chat_{self.chat_room_id}'
        
        # Check if user is authenticated
        if self.scope['user'] == AnonymousUser():
            await self.close()
            return
        
        # Check if user has access to this chat room
        if not await self.can_access_chat_room():
            await self.close()
            return
        
        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
        
        # Send connection confirmation
        await self.send(text_data=json.dumps({
            'type': 'connection_established',
            'message': 'Connected to chat room'
        }))
        
        # Mark messages as read
        await self.mark_messages_as_read()
    
    async def disconnect(self, close_code):
        """Handle WebSocket disconnection."""
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
    
    async def receive(self, text_data):
        """Handle incoming WebSocket messages."""
        try:
            text_data_json = json.loads(text_data)
            message_type = text_data_json.get('type', 'chat_message')
            
            if message_type == 'chat_message':
                message_content = text_data_json.get('message', '').strip()
                
                if not message_content:
                    return
                
                # Save message to database
                message = await self.save_message(message_content)
                
                # Send message to room group
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        'type': 'chat_message',
                        'message': message_content,
                        'sender_id': self.scope['user'].id,
                        'sender_username': self.scope['user'].username,
                        'timestamp': message.timestamp.isoformat(),
                        'message_id': message.id
                    }
                )
                
                # Create notification for other user
                await self.create_notification(message)
                
            elif message_type == 'typing':
                # Send typing indicator
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        'type': 'user_typing',
                        'user_id': self.scope['user'].id,
                        'username': self.scope['user'].username
                    }
                )
                
            elif message_type == 'read_messages':
                # Mark messages as read
                await self.mark_messages_as_read()
                
        except json.JSONDecodeError:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': 'Invalid JSON format'
            }))
        except Exception as e:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': f'Error processing message: {str(e)}'
            }))
    
    async def chat_message(self, event):
        """Send chat message to WebSocket."""
        await self.send(text_data=json.dumps({
            'type': 'chat_message',
            'message': event['message'],
            'sender_id': event['sender_id'],
            'sender_username': event['sender_username'],
            'timestamp': event['timestamp'],
            'message_id': event['message_id']
        }))
    
    async def user_typing(self, event):
        """Send typing indicator to WebSocket."""
        await self.send(text_data=json.dumps({
            'type': 'user_typing',
            'user_id': event['user_id'],
            'username': event['username']
        }))
    
    @database_sync_to_async
    def can_access_chat_room(self):
        """Check if user can access this chat room."""
        try:
            chat_room = ChatRoom.objects.get(id=self.chat_room_id)
            user = self.scope['user']
            
            # User must be either applicant or poster
            return user in [chat_room.applicant, chat_room.poster]
        except ChatRoom.DoesNotExist:
            return False
    
    @database_sync_to_async
    def save_message(self, content):
        """Save message to database."""
        chat_room = ChatRoom.objects.get(id=self.chat_room_id)
        message = Message.objects.create(
            chat_room=chat_room,
            sender=self.scope['user'],
            content=content
        )
        return message
    
    @database_sync_to_async
    def mark_messages_as_read(self):
        """Mark messages as read for the current user."""
        chat_room = ChatRoom.objects.get(id=self.chat_room_id)
        user = self.scope['user']
        
        # Mark unread messages from other user as read
        Message.objects.filter(
            chat_room=chat_room,
            sender__in=[chat_room.applicant, chat_room.poster],
            is_read=False
        ).exclude(
            sender=user
        ).update(is_read=True)
    
    @database_sync_to_async
    def create_notification(self, message):
        """Create notification for the other user."""
        chat_room = message.chat_room
        sender = message.sender
        
        # Determine recipient
        if sender == chat_room.applicant:
            recipient = chat_room.poster
        else:
            recipient = chat_room.applicant
        
        # Create notification
        ChatNotification.objects.create(
            recipient=recipient,
            sender=sender,
            chat_room=chat_room,
            notification_type='new_message',
            message=f'New message from {sender.username} in {chat_room.job_post.title}'
        )

class NotificationConsumer(AsyncWebsocketConsumer):
    """Consumer for real-time notifications."""
    
    async def connect(self):
        """Handle WebSocket connection for notifications."""
        if self.scope['user'] == AnonymousUser():
            await self.close()
            return
        
        self.user_group_name = f'user_{self.scope["user"].id}'
        
        # Join user's notification group
        await self.channel_layer.group_add(
            self.user_group_name,
            self.channel_name
        )
        
        await self.accept()
        
        # Send connection confirmation
        await self.send(text_data=json.dumps({
            'type': 'notification_connected',
            'message': 'Connected to notifications'
        }))
    
    async def disconnect(self, close_code):
        """Handle WebSocket disconnection."""
        await self.channel_layer.group_discard(
            self.user_group_name,
            self.channel_name
        )
    
    async def notification_message(self, event):
        """Send notification to WebSocket."""
        await self.send(text_data=json.dumps({
            'type': 'notification',
            'notification_type': event['notification_type'],
            'message': event['message'],
            'sender_username': event['sender_username'],
            'chat_room_id': event['chat_room_id']
        }))
