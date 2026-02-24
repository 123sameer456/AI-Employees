from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import IntegrationViewSet, AIEmployeeViewSet

router = DefaultRouter()
router.register(r'integrations', IntegrationViewSet, basename='integration')
router.register(r'ai-employees', AIEmployeeViewSet, basename='ai-employee')

urlpatterns = [
    path('', include(router.urls)),
]
