from django.contrib import admin
from .models import Integration


@admin.register(Integration)
class IntegrationAdmin(admin.ModelAdmin):
    list_display = ['id', 'heading', 'status', 'created_at', 'updated_at']
    list_filter = ['status', 'created_at']
    search_fields = ['heading', 'paragraph']
    list_editable = ['status']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']

    fieldsets = (
        ('Content', {
            'fields': ('logo', 'heading', 'paragraph')
        }),
        ('Settings', {
            'fields': ('status',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
