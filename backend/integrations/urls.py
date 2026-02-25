from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import IntegrationViewSet, AIEmployeeViewSet, AITeamViewSet

router = DefaultRouter()
router.register(r'integrations', IntegrationViewSet, basename='integration')
router.register(r'ai-employees', AIEmployeeViewSet, basename='ai-employee')
router.register(r'ai-teams', AITeamViewSet, basename='ai-team')

urlpatterns = [
    path('', include(router.urls)),
]
