"""
URL configuration for accounts app.
"""
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'accounts'

urlpatterns = [
    # Authentication views
    path('login/', auth_views.LoginView.as_view(template_name='accounts/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('register/', views.register, name='register'),
    
    # Profile views
    path('profile/edit/', views.profile_edit, name='profile_edit'),
    
    # MFA views
    path('mfa/verify/', views.mfa_verify, name='mfa_verify'),
    path('mfa/send/', views.mfa_send, name='mfa_send'),
]
