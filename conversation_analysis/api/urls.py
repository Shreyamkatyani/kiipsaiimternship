"""
URL routing for conversation analysis API
"""
from django.urls import path
from .views import (
    ConversationCreateView,
    ConversationAnalyzeView,
    ConversationReportsView,
    ConversationDetailView
)

urlpatterns = [
    path('conversations/', ConversationCreateView.as_view(), name='conversation-create'),
    path('conversations/<int:pk>/', ConversationDetailView.as_view(), name='conversation-detail'),
    path('analyse/', ConversationAnalyzeView.as_view(), name='conversation-analyze'),
    path('reports/', ConversationReportsView.as_view(), name='conversation-reports'),
]
