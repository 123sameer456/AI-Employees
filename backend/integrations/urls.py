from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import IntegrationViewSet, AIEmployeeViewSet, AITeamViewSet, RegisterAPI, LoginAPI, UserProfileAPI

router = DefaultRouter()
router.register(r'integrations', IntegrationViewSet, basename='integration')
router.register(r'ai-employees', AIEmployeeViewSet, basename='ai-employee')
router.register(r'ai-teams', AITeamViewSet, basename='ai-team')

urlpatterns = [
    path('', include(router.urls)),
    path('auth/register/', RegisterAPI.as_view(), name='auth_register'),
    path('auth/login/', LoginAPI.as_view(), name='auth_login'),
    path('auth/profile/', UserProfileAPI.as_view(), name='auth_profile'),
]
