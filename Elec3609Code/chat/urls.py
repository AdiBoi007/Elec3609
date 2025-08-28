from django.urls import path
from . import views

app_name = 'chat'

urlpatterns = [
    path('', views.chat_list, name='chat_list'),
    path('<int:chat_room_id>/', views.chat_room, name='chat_room'),
    path('start/<int:job_id>/<int:applicant_id>/', views.start_chat, name='start_chat'),
    path('<int:chat_room_id>/messages/', views.get_messages, name='get_messages'),
    path('<int:chat_room_id>/read/', views.mark_as_read, name='mark_as_read'),
]
