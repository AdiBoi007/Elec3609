"""
Admin configuration for moderation app.
"""
from django.contrib import admin
from .models import Report


class ReportAdmin(admin.ModelAdmin):
    """Admin for Report model."""
    list_display = ['job_post', 'reporter', 'status', 'created_at', 'resolved_by', 'resolved_at']
    list_filter = ['status', 'created_at', 'resolved_at']
    search_fields = ['job_post__title', 'reporter__username', 'reason']
    readonly_fields = ['created_at']
    
    def get_queryset(self, request):
        """Optimize queryset with select_related."""
        return super().get_queryset(request).select_related(
            'job_post', 'reporter', 'resolved_by'
        )


admin.site.register(Report, ReportAdmin)
