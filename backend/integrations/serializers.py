from rest_framework import serializers
from .models import Integration, AIEmployee


class IntegrationSerializer(serializers.ModelSerializer):
    logo_url = serializers.SerializerMethodField()

    class Meta:
        model = Integration
        fields = [
            'id', 'logo', 'logo_url', 'heading',
            'paragraph', 'status', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_logo_url(self, obj):
        request = self.context.get('request')
        if obj.logo and request:
            return request.build_absolute_uri(obj.logo.url)
        return None


class AIEmployeeSerializer(serializers.ModelSerializer):
    photo_url = serializers.SerializerMethodField()
    integration_ids = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Integration.objects.filter(status='active'),
        source='integrations',
        required=False,
    )
    integrations_detail = serializers.SerializerMethodField()
    integration_count = serializers.SerializerMethodField()

    class Meta:
        model = AIEmployee
        fields = [
            'id', 'name', 'job_title', 'job_description',
            'position', 'ai_model', 'employment_status',
            'photo', 'photo_url',
            'integration_ids', 'integrations_detail', 'integration_count',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_photo_url(self, obj):
        request = self.context.get('request')
        if obj.photo and request:
            return request.build_absolute_uri(obj.photo.url)
        return None

    def get_integrations_detail(self, obj):
        request = self.context.get('request')
        return [
            {
                'id': i.id,
                'heading': i.heading,
                'logo_url': request.build_absolute_uri(i.logo.url) if i.logo and request else None,
            }
            for i in obj.integrations.all()
        ]

    def get_integration_count(self, obj):
        return obj.integrations.count()
