"""
URL configuration for jobs app.
"""
from django.urls import path
from . import views

app_name = 'jobs'

urlpatterns = [
    # Public views
    path('', views.landing, name='landing'),
    path('jobs/', views.home, name='home'),
    path('<int:job_id>/', views.job_detail, name='job_detail'),
    
    # Authenticated views
    path('new/', views.post_job, name='post_job'),
    path('<int:job_id>/edit/', views.edit_job, name='edit_job'),
    path('<int:job_id>/delete/', views.delete_job, name='delete_job'),
    
    # My area
    path('me/', views.my_area, name='my_area'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('me/posts/', views.my_posts, name='my_posts'),
    path('me/applications/', views.my_applications, name='my_applications'),
    path('me/bookmarks/', views.my_bookmarks, name='my_bookmarks'),
]
