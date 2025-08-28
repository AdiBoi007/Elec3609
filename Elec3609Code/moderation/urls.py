"""
URL configuration for moderation app.
"""
from django.urls import path
from . import views

app_name = 'moderation'

urlpatterns = [
    path('reports/', views.report_list, name='report_list'),
    path('reports/<int:report_id>/', views.report_detail, name='report_detail'),
    path('reports/<int:report_id>/resolve/', views.resolve_report, name='resolve_report'),
    path('jobs/<int:job_id>/toggle-visibility/', views.toggle_job_visibility, name='toggle_job_visibility'),
    path('jobs/bulk-moderate/', views.bulk_moderate_jobs, name='bulk_moderate_jobs'),
    path('jobs/<int:job_id>/approve/', views.approve_job, name='approve_job'),
    path('jobs/<int:job_id>/reject/', views.reject_job, name='reject_job'),
]
