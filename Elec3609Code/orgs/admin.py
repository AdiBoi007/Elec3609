"""
Admin configuration for orgs app.
"""
from django.contrib import admin
from .models import Organization, UserOrganization


class UserOrganizationInline(admin.TabularInline):
    """Inline admin for UserOrganization model."""
    model = UserOrganization
    extra = 1


class OrganizationAdmin(admin.ModelAdmin):
    """Admin for Organization model."""
    list_display = ['name', 'website', 'created_at']
    search_fields = ['name']
    inlines = [UserOrganizationInline]


class UserOrganizationAdmin(admin.ModelAdmin):
    """Admin for UserOrganization model."""
    list_display = ['user', 'organization', 'role', 'created_at']
    list_filter = ['role', 'created_at']
    search_fields = ['user__username', 'organization__name']


admin.site.register(Organization, OrganizationAdmin)
admin.site.register(UserOrganization, UserOrganizationAdmin)
