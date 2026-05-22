from rest_framework import serializers
from .models import Integration, AIEmployee, AITeam, TeamResource, UserProfile, AccountIntegration, UserIntegration, UserMedia
from django.contrib.auth.models import User


class IntegrationSerializer(serializers.ModelSerializer):
    logo_url = serializers.SerializerMethodField()
    status = serializers.SerializerMethodField()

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

    def get_status(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            profile = getattr(request.user, 'profile', None)
            if profile:
                user_int = obj.user_integrations.filter(profile=profile).first()
                if user_int:
                    return user_int.status
        return 'enable'


class AIEmployeeSerializer(serializers.ModelSerializer):
    photo_url = serializers.SerializerMethodField()
    integration_ids = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Integration.objects.all(),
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
        profile = getattr(request.user, 'profile', None) if request and request.user.is_authenticated else None
        
        details = []
        for i in obj.integrations.all():
            is_active = False
            if profile:
                user_int = i.user_integrations.filter(profile=profile).first()
                if user_int and user_int.status == 'active':
                    is_active = True
            
            if is_active:
                details.append({
                    'id': i.id,
                    'heading': i.heading,
                    'logo_url': request.build_absolute_uri(i.logo.url) if i.logo and request else None,
                })
        return details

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


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email')


class RegisterSerializer(serializers.ModelSerializer):
    agency_logo = serializers.ImageField(write_only=True, required=False)

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password', 'agency_logo')
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        logo = validated_data.pop('agency_logo', None)
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email', ''),
            password=validated_data['password']
        )
        profile = UserProfile.objects.create(user=user)
        if logo:
            profile.agency_logo = logo
            profile.save()
        return user


class UserProfileSerializer(serializers.ModelSerializer):
    username       = serializers.ReadOnlyField(source='user.username')
    email          = serializers.ReadOnlyField(source='user.email')
    agency_logo_url = serializers.SerializerMethodField()
    # Returns {key_env_name: True} for each saved AccountIntegration row.
    # We return True (not the actual key value) so secrets never leave the server.
    platform_keys  = serializers.SerializerMethodField()

    class Meta:
        model  = UserProfile
        fields = ('id', 'username', 'email', 'agency_logo', 'agency_logo_url', 'platform_keys')
        read_only_fields = ('username', 'email', 'agency_logo_url', 'platform_keys')

    def get_agency_logo_url(self, obj):
        request = self.context.get('request')
        if obj.agency_logo and request:
            return request.build_absolute_uri(obj.agency_logo.url)
        return None

    def get_platform_keys(self, obj):
        """
        Build a dict of { key_env_name: True } from AccountIntegration rows.
        The frontend only needs to know *whether* a key is saved, not the value.
        """
        return {
            ai.key_env_name: True
            for ai in obj.account_integrations.select_related('integration').all()
        }


class UserMediaSerializer(serializers.ModelSerializer):
    file_url = serializers.SerializerMethodField()

    class Meta:
        model = UserMedia
        fields = ['id', 'media_type', 'file', 'file_url', 'created_at']
        read_only_fields = ['id', 'created_at']

    def get_file_url(self, obj):
        request = self.context.get('request')
        if obj.file and request:
            return request.build_absolute_uri(obj.file.url)
        return None

