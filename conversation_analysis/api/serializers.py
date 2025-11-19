"""
Serializers for conversation analysis API
"""
from rest_framework import serializers
from .models import Conversation, Message, ConversationAnalysis


class MessageSerializer(serializers.ModelSerializer):
    """Serializer for Message model"""
    
    class Meta:
        model = Message
        fields = ['id', 'sender', 'text', 'timestamp']
        read_only_fields = ['id', 'timestamp']


class ConversationAnalysisSerializer(serializers.ModelSerializer):
    """Serializer for ConversationAnalysis model"""
    
    class Meta:
        model = ConversationAnalysis
        fields = [
            'id',
            'clarity_score',
            'relevance_score',
            'accuracy_score',
            'completeness_score',
            'sentiment',
            'empathy_score',
            'avg_response_time',
            'resolution_status',
            'escalation_needed',
            'fallback_count',
            'overall_score',
            'created_at',
            'updated_at',
        ]
        read_only_fields = fields


class ConversationSerializer(serializers.ModelSerializer):
    """Serializer for Conversation model"""
    messages = MessageSerializer(many=True, read_only=True)
    analysis = ConversationAnalysisSerializer(read_only=True)
    
    class Meta:
        model = Conversation
        fields = ['id', 'title', 'created_at', 'is_analyzed', 'messages', 'analysis']
        read_only_fields = ['id', 'created_at', 'is_analyzed']


class ConversationCreateSerializer(serializers.Serializer):
    """Serializer for creating conversations with messages"""
    title = serializers.CharField(max_length=255, required=False, default="Untitled Conversation")
    messages = serializers.ListField(
        child=serializers.DictField(),
        min_length=1,
        help_text="List of messages with 'sender' and 'message' fields"
    )
    
    def validate_messages(self, value):
        """Validate message format"""
        for idx, msg in enumerate(value):
            if 'sender' not in msg:
                raise serializers.ValidationError(
                    f"Message at index {idx} missing 'sender' field"
                )
            if 'message' not in msg:
                raise serializers.ValidationError(
                    f"Message at index {idx} missing 'message' field"
                )
            if msg['sender'] not in ['user', 'ai']:
                raise serializers.ValidationError(
                    f"Message at index {idx} has invalid sender: {msg['sender']}. Must be 'user' or 'ai'"
                )
        return value
    
    def create(self, validated_data):
        """Create conversation with messages"""
        messages_data = validated_data.pop('messages')
        title = validated_data.get('title', 'Untitled Conversation')
        
        # Create conversation
        conversation = Conversation.objects.create(title=title)
        
        # Create messages
        for msg_data in messages_data:
            Message.objects.create(
                conversation=conversation,
                sender=msg_data['sender'],
                text=msg_data['message']
            )
        
        return conversation


class AnalyzeRequestSerializer(serializers.Serializer):
    """Serializer for analysis request"""
    conversation_id = serializers.IntegerField(
        help_text="ID of the conversation to analyze"
    )
    
    def validate_conversation_id(self, value):
        """Validate that conversation exists"""
        if not Conversation.objects.filter(id=value).exists():
            raise serializers.ValidationError(
                f"Conversation with ID {value} does not exist"
            )
        return value
