from rest_framework import viewsets, filters, status, parsers
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser, AllowAny
from rest_framework.views import APIView
from .models import Integration, AIEmployee, AITeam, TeamResource, AccountIntegration, UserIntegration, UserMedia
from .serializers import (
    IntegrationSerializer, AIEmployeeSerializer,
    AITeamSerializer, TeamResourceSerializer,
    RegisterSerializer, UserSerializer, UserProfileSerializer, UserMediaSerializer
)
from rest_framework import generics, permissions
from rest_framework.authtoken.models import Token
from django.contrib.auth import authenticate
from .models import UserProfile


class IntegrationViewSet(viewsets.ModelViewSet):
    serializer_class = IntegrationSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['heading', 'paragraph']
    ordering_fields = ['created_at', 'heading', 'status']
    ordering = ['-created_at']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdminUser()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        qs = Integration.objects.all()
        status_filter = self.request.query_params.get('status')
        if status_filter and self.request.user.is_authenticated:
            profile = getattr(self.request.user, 'profile', None)
            if profile:
                if status_filter == 'enable':
                    qs = qs.exclude(user_integrations__profile=profile, user_integrations__status__in=['active', 'deactive'])
                else:
                    qs = qs.filter(user_integrations__profile=profile, user_integrations__status=status_filter)
        return qs

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context

    @action(detail=True, methods=['patch'], url_path='toggle-status')
    def toggle_status(self, request, pk=None):
        integration = self.get_object()
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        user_int, _ = UserIntegration.objects.get_or_create(
            profile=profile, integration=integration,
            defaults={'status': 'enable'}
        )
        new_status = request.data.get('status')
        valid_transitions = {
            'enable': ['active'],
            'active': ['deactive'],
            'deactive': ['active'],
        }
        allowed = valid_transitions.get(user_int.status, [])
        if new_status not in allowed:
            return Response(
                {'error': f'Cannot transition from "{user_int.status}" to "{new_status}"'},
                status=status.HTTP_400_BAD_REQUEST
            )
        user_int.status = new_status
        user_int.save()
        return Response(self.get_serializer(integration).data)


class AIEmployeeViewSet(viewsets.ModelViewSet):
    queryset = AIEmployee.objects.all()
    serializer_class = AIEmployeeSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'job_title', 'job_description']
    ordering_fields = ['created_at', 'name', 'employment_status']
    ordering = ['-created_at']

    def get_permissions(self):
        return [permissions.IsAuthenticated()]

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context

    def get_queryset(self):
        if not self.request.user.is_authenticated:
            return AIEmployee.objects.none()
        profile = getattr(self.request.user, 'profile', None)
        qs = AIEmployee.objects.filter(profile=profile)
        position_filter = self.request.query_params.get('position_in')
        if position_filter:
            positions = position_filter.split(',')
            qs = qs.filter(position__in=positions)
        exclude_positions = self.request.query_params.get('exclude_positions')
        if exclude_positions:
            positions = exclude_positions.split(',')
            qs = qs.exclude(position__in=positions)
        return qs

    def perform_create(self, serializer):
        profile, _ = UserProfile.objects.get_or_create(user=self.request.user)
        serializer.save(profile=profile)

    def update(self, request, *args, **kwargs):
        # DRF request.data is immutable if it's a QueryDict from FormData
        data = request.data.copy() if hasattr(request.data, 'copy') else request.data
        if data.get('clear_integrations') == 'true':
            if hasattr(data, 'setlist'):
                data.setlist('integration_ids', [])
            else:
                data['integration_ids'] = []

        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)


class AITeamViewSet(viewsets.ModelViewSet):
    queryset = AITeam.objects.all()
    serializer_class = AITeamSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'goal']
    ordering_fields = ['created_at', 'name', 'status']
    ordering = ['-created_at']
    parser_classes = [parsers.MultiPartParser, parsers.FormParser, parsers.JSONParser]

    def get_permissions(self):
        return [permissions.IsAuthenticated()]

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context

    def get_queryset(self):
        if not self.request.user.is_authenticated:
            return AITeam.objects.none()
        profile = getattr(self.request.user, 'profile', None)
        return AITeam.objects.filter(profile=profile)

    def create(self, request, *args, **kwargs):
        # Save team first, then attach resources separately
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        team = serializer.save(profile=profile)
        self._save_resources(team, request)
        return Response(self.get_serializer(team).data, status=status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        team = serializer.save()
        self._save_resources(team, request)
        return Response(self.get_serializer(team).data)

    def _save_resources(self, team, request):
        # Handle file uploads — key: resource_files (multiple)
        files = request.FILES.getlist('resource_files')
        for f in files:
            TeamResource.objects.create(
                team=team,
                resource_type='file',
                file=f,
                name=f.name,
            )
        # Handle URL strings — key: resource_urls (multiple, comma-sep or repeated key)
        urls = request.POST.getlist('resource_urls')
        for u in urls:
            u = u.strip()
            if u:
                TeamResource.objects.create(
                    team=team,
                    resource_type='url',
                    url=u,
                    name=u,
                )

    @action(detail=True, methods=['delete'], url_path='resources/(?P<resource_id>[0-9]+)')
    def delete_resource(self, request, pk=None, resource_id=None):
        try:
            resource = TeamResource.objects.get(id=resource_id, team_id=pk)
            resource.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        except TeamResource.DoesNotExist:
            return Response({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)


# --- Auth & Profile ---

class RegisterAPI(generics.GenericAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]
    parser_classes = [parsers.MultiPartParser, parsers.FormParser, parsers.JSONParser]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        token, created = Token.objects.get_or_create(user=user)
        return Response({
            "user": UserSerializer(user, context=self.get_serializer_context()).data,
            "token": token.key
        }, status=status.HTTP_201_CREATED)


class LoginAPI(generics.GenericAPIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        username = request.data.get('username')
        password = request.data.get('password')
        user = authenticate(username=username, password=password)
        if user:
            token, created = Token.objects.get_or_create(user=user)
            return Response({
                "user": UserSerializer(user, context=self.get_serializer_context()).data,
                "token": token.key
            })
        return Response({"error": "Invalid Credentials"}, status=status.HTTP_400_BAD_REQUEST)


class UserProfileAPI(generics.RetrieveUpdateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = UserProfileSerializer
    parser_classes = [parsers.MultiPartParser, parsers.FormParser, parsers.JSONParser]

    def get_object(self):
        profile, created = UserProfile.objects.get_or_create(user=self.request.user)
        return profile


class IntegrationKeyAPI(APIView):
    """
    Manage per-account API keys for integrations.
    Keys are stored in the AccountIntegration table (relational, one row per
    profile+integration pair) rather than the flat platform_keys JSONField.

    POST  /api/v1/auth/integration-key/
        Body: {
            "integration_id": 3,
            "key_name": "TAVILY_API_KEY",
            "key_value": "tvly-..."
        }
        Creates or updates the AccountIntegration row.

    DELETE /api/v1/auth/integration-key/<key_name>/
        Deletes the AccountIntegration row matching this profile + key_env_name.
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        integration_id = request.data.get('integration_id')
        key_name       = request.data.get('key_name', '').strip()
        key_value      = request.data.get('key_value', '').strip()

        if not integration_id:
            return Response({'error': 'integration_id is required.'}, status=status.HTTP_400_BAD_REQUEST)
        if not key_name:
            return Response({'error': 'key_name is required.'}, status=status.HTTP_400_BAD_REQUEST)
        if not key_value:
            return Response({'error': 'key_value is required.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            integration = Integration.objects.get(id=integration_id)
        except Integration.DoesNotExist:
            return Response({'error': 'Integration not found.'}, status=status.HTTP_404_NOT_FOUND)

        profile, _ = UserProfile.objects.get_or_create(user=request.user)

        # Create or update — one row per profile+integration
        AccountIntegration.objects.update_or_create(
            profile=profile,
            integration=integration,
            defaults={
                'api_key':      key_value,
                'key_env_name': key_name,
            },
        )

        return Response({'saved': True, 'key_name': key_name}, status=status.HTTP_200_OK)

    def delete(self, request, key_name=None, *args, **kwargs):
        if not key_name:
            return Response({'error': 'key_name is required in the URL.'}, status=status.HTTP_400_BAD_REQUEST)

        profile, _ = UserProfile.objects.get_or_create(user=request.user)

        deleted, _ = AccountIntegration.objects.filter(
            profile=profile, key_env_name=key_name
        ).delete()

        if not deleted:
            return Response(
                {'error': f'No saved key "{key_name}" found for your account.'},
                status=status.HTTP_404_NOT_FOUND
            )

        return Response({'deleted': True, 'key_name': key_name}, status=status.HTTP_200_OK)


class UserMediaViewSet(viewsets.ModelViewSet):
    serializer_class = UserMediaSerializer
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [parsers.MultiPartParser, parsers.FormParser]

    def get_queryset(self):
        profile, _ = UserProfile.objects.get_or_create(user=self.request.user)
        qs = UserMedia.objects.filter(profile=profile)
        media_type = self.request.query_params.get('media_type')
        if media_type:
            qs = qs.filter(media_type=media_type)
        return qs

    def perform_create(self, serializer):
        profile, _ = UserProfile.objects.get_or_create(user=self.request.user)
        serializer.save(profile=profile)

    def perform_destroy(self, instance):
        if instance.file:
            try:
                instance.file.delete(save=False)
            except Exception as e:
                import logging
                logging.getLogger(__name__).warning(f"Could not delete physical file {instance.file.name}: {e}")
        instance.delete()

