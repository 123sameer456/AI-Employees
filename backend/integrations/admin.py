from django.contrib import admin
from .models import Integration, AIEmployee, AITeam


@admin.register(Integration)
class IntegrationAdmin(admin.ModelAdmin):
    list_display = ['id', 'heading', 'status', 'created_at', 'updated_at']
    list_filter = ['status', 'created_at']
    search_fields = ['heading', 'paragraph']
    list_editable = ['status']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']

    fieldsets = (
        ('Content', {'fields': ('logo', 'heading', 'paragraph')}),
        ('Settings', {'fields': ('status',)}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )


@admin.register(AIEmployee)
class AIEmployeeAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'job_title', 'position', 'ai_model', 'employment_status', 'created_at']
    list_filter = ['employment_status', 'position', 'ai_model']
    search_fields = ['name', 'job_title', 'job_description']
    filter_horizontal = ['integrations']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']


@admin.register(AITeam)
class AITeamAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'team_lead', 'status', 'created_at']
    list_filter = ['status']
    search_fields = ['name', 'goal']
    filter_horizontal = ['members']
    readonly_fields = ['created_at', 'updated_at']
