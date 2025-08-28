"""
URL configuration for campusjobs project.
"""
import os
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('api/', include('api.urls')),
    path('', include('jobs.urls')),
    path('moderator/', include('moderation.urls')),
    path('chat/', include('chat.urls')),  # Add chat URLs
]

# Always serve static and media files for now (we'll restrict this later)
from django.views.static import serve
urlpatterns += [
    path('static/<path:path>', serve, {'document_root': settings.STATIC_ROOT}),
    path('media/<path:path>', serve, {'document_root': settings.MEDIA_ROOT}),
]
