from django.urls import path
from . import views

urlpatterns = [
    path('<str:chat_key>/messages/', views.messages, name='chat-messages'),
    path('<str:chat_key>/agent-reply/', views.agent_reply, name='agent-reply'),
]