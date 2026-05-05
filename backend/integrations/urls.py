from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import IntegrationViewSet, AIEmployeeViewSet, AITeamViewSet, RegisterAPI, LoginAPI, UserProfileAPI, IntegrationKeyAPI

router = DefaultRouter()
router.register(r'integrations', IntegrationViewSet, basename='integration')
router.register(r'ai-employees', AIEmployeeViewSet, basename='ai-employee')
router.register(r'ai-teams', AITeamViewSet, basename='ai-team')

urlpatterns = [
    path('', include(router.urls)),
    path('auth/register/', RegisterAPI.as_view(), name='auth_register'),
    path('auth/login/', LoginAPI.as_view(), name='auth_login'),
    path('auth/profile/', UserProfileAPI.as_view(), name='auth_profile'),
    path('auth/integration-key/', IntegrationKeyAPI.as_view(), name='integration_key_save'),
    path('auth/integration-key/<str:key_name>/', IntegrationKeyAPI.as_view(), name='integration_key_delete'),
]
