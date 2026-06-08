from django.urls import path
from . import views

urlpatterns = [
    path('<str:chat_key>/messages/', views.messages, name='chat-messages'),
    path('<str:chat_key>/agent-reply/', views.agent_reply, name='agent-reply'),
    path('<str:chat_key>/team-reply/', views.team_agent_reply, name='team-agent-reply'),
    path('social_posts/', views.social_posts, name='social-posts'),
]