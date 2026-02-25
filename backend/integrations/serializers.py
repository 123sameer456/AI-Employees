from rest_framework import serializers
from .models import Integration, AIEmployee, AITeam, TeamResource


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


class TeamResourceSerializer(serializers.ModelSerializer):
    file_url = serializers.SerializerMethodField()

    class Meta:
        model = TeamResource
        fields = ['id', 'resource_type', 'file', 'file_url', 'url', 'name', 'created_at']
        read_only_fields = ['id', 'created_at']

    def get_file_url(self, obj):
        request = self.context.get('request')
        if obj.file and request:
            return request.build_absolute_uri(obj.file.url)
        return None


class AITeamSerializer(serializers.ModelSerializer):
    # Write: accept IDs
    team_lead_id = serializers.PrimaryKeyRelatedField(
        queryset=AIEmployee.objects.filter(position__in=['tl', 'manager', 'hod']),
        source='team_lead',
        required=False,
        allow_null=True,
    )
    member_ids = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=AIEmployee.objects.all(),
        source='members',
        required=False,
    )
    # Read: detailed info
    team_lead_detail = serializers.SerializerMethodField()
    members_detail = serializers.SerializerMethodField()
    member_count = serializers.SerializerMethodField()
    resources = serializers.SerializerMethodField()

    class Meta:
        model = AITeam
        fields = [
            'id', 'name', 'goal', 'status',
            'team_lead_id', 'team_lead_detail',
            'member_ids', 'members_detail', 'member_count',
            'resources',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_team_lead_detail(self, obj):
        if not obj.team_lead:
            return None
        request = self.context.get('request')
        return {
            'id': obj.team_lead.id,
            'name': obj.team_lead.name,
            'job_title': obj.team_lead.job_title,
            'position': obj.team_lead.position,
            'photo_url': request.build_absolute_uri(obj.team_lead.photo.url)
                         if obj.team_lead.photo and request else None,
        }

    def get_members_detail(self, obj):
        request = self.context.get('request')
        return [
            {
                'id': m.id,
                'name': m.name,
                'job_title': m.job_title,
                'position': m.position,
                'photo_url': request.build_absolute_uri(m.photo.url)
                             if m.photo and request else None,
            }
            for m in obj.members.all()
        ]

    def get_member_count(self, obj):
        return obj.members.count()

    def get_resources(self, obj):
        request = self.context.get('request')
        return TeamResourceSerializer(
            obj.resources.all(), many=True, context={'request': request}
        ).data
