"""
API views for conversation analysis
"""
from rest_framework import status, generics
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404

from .models import Conversation, ConversationAnalysis
from .serializers import (
    ConversationSerializer,
    ConversationCreateSerializer,
    AnalyzeRequestSerializer,
    ConversationAnalysisSerializer
)
from .analyzer import ConversationAnalyzer


class ConversationCreateView(APIView):
    """
    POST /api/conversations/
    Create a new conversation with messages
    """
    
    def post(self, request):
        serializer = ConversationCreateSerializer(data=request.data)
        
        if serializer.is_valid():
            conversation = serializer.save()
            response_serializer = ConversationSerializer(conversation)
            
            return Response(
                {
                    'message': 'Conversation created successfully',
                    'conversation': response_serializer.data
                },
                status=status.HTTP_201_CREATED
            )
        
        return Response(
            {'error': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )


class ConversationAnalyzeView(APIView):
    """
    POST /api/analyse/
    Trigger analysis on a specific conversation
    """
    
    def post(self, request):
        serializer = AnalyzeRequestSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(
                {'error': serializer.errors},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        conversation_id = serializer.validated_data['conversation_id']
        conversation = get_object_or_404(Conversation, id=conversation_id)
        
        # Check if conversation has messages
        if not conversation.messages.exists():
            return Response(
                {'error': 'Conversation has no messages to analyze'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Perform analysis
        analyzer = ConversationAnalyzer(conversation)
        metrics = analyzer.analyze()
        
        # Calculate overall score
        metrics['overall_score'] = analyzer.calculate_overall_score(metrics)
        
        # Create or update analysis
        analysis, created = ConversationAnalysis.objects.update_or_create(
            conversation=conversation,
            defaults=metrics
        )
        
        # Mark conversation as analyzed
        conversation.is_analyzed = True
        conversation.save()
        
        response_data = {
            'message': 'Analysis completed successfully',
            'conversation_id': conversation.id,
            'analysis': ConversationAnalysisSerializer(analysis).data
        }
        
        return Response(response_data, status=status.HTTP_200_OK)


class ConversationReportsView(generics.ListAPIView):
    """
    GET /api/reports/
    List all conversation analysis results
    """
    queryset = ConversationAnalysis.objects.all()
    serializer_class = ConversationAnalysisSerializer
    
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        
        # Add summary statistics
        total_analyses = queryset.count()
        avg_score = 0
        escalations = 0
        resolutions = 0
        
        if total_analyses > 0:
            avg_score = sum(a.overall_score for a in queryset) / total_analyses
            escalations = queryset.filter(escalation_needed=True).count()
            resolutions = queryset.filter(resolution_status=True).count()
        
        return Response({
            'total_analyses': total_analyses,
            'average_score': round(avg_score, 2),
            'escalations_needed': escalations,
            'resolutions': resolutions,
            'analyses': serializer.data
        })


class ConversationDetailView(generics.RetrieveAPIView):
    """
    GET /api/conversations/<id>/
    Get details of a specific conversation with its analysis
    """
    queryset = Conversation.objects.all()
    serializer_class = ConversationSerializer
