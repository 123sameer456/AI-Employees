from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser, AllowAny
from .models import Integration
from .serializers import IntegrationSerializer


class IntegrationViewSet(viewsets.ModelViewSet):
    serializer_class = IntegrationSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['heading', 'paragraph']
    ordering_fields = ['created_at', 'heading', 'status']
    ordering = ['-created_at']

    def get_permissions(self):
        # Admin-only for create, update, delete
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdminUser()]
        # Everyone can read and toggle status
        return [AllowAny()]

    def get_queryset(self):
        qs = Integration.objects.all()
        status_filter = self.request.query_params.get('status')
        if status_filter:
            qs = qs.filter(status=status_filter)
        return qs

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context

    @action(detail=True, methods=['patch'], url_path='toggle-status')
    def toggle_status(self, request, pk=None):
        """
        End-user action to toggle integration status.
        enable -> active (Enable button clicked)
        active -> deactive (Unsubscribe clicked)
        deactive -> active (Subscribe clicked)
        """
        integration = self.get_object()
        new_status = request.data.get('status')

        valid_transitions = {
            'enable': ['active'],
            'active': ['deactive'],
            'deactive': ['active'],
        }

        allowed = valid_transitions.get(integration.status, [])

        if new_status not in allowed:
            return Response(
                {'error': f'Cannot transition from "{integration.status}" to "{new_status}"'},
                status=status.HTTP_400_BAD_REQUEST
            )

        integration.status = new_status
        integration.save()

        serializer = self.get_serializer(integration)
        return Response(serializer.data)
