"""
URL configuration for API app.
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'jobs', views.JobPostViewSet, basename='job')
router.register(r'applications', views.ApplicationViewSet, basename='application')
router.register(r'locations', views.LocationViewSet, basename='location')
router.register(r'profile', views.ProfileViewSet, basename='profile')

urlpatterns = [
    path('', include(router.urls)),
]
