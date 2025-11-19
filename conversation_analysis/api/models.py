from django.db import models


class Conversation(models.Model):
    """Model to store conversation metadata"""
    title = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    is_analyzed = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.created_at.strftime('%Y-%m-%d %H:%M')}"


class Message(models.Model):
    """Model to store individual messages in a conversation"""
    SENDER_CHOICES = [
        ('user', 'User'),
        ('ai', 'AI'),
    ]
    
    conversation = models.ForeignKey(
        Conversation, 
        on_delete=models.CASCADE, 
        related_name='messages'
    )
    sender = models.CharField(max_length=20, choices=SENDER_CHOICES)
    text = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['timestamp']
    
    def __str__(self):
        return f"{self.sender}: {self.text[:50]}"


class ConversationAnalysis(models.Model):
    """Model to store comprehensive conversation analysis results"""
    conversation = models.OneToOneField(
        Conversation, 
        on_delete=models.CASCADE, 
        related_name='analysis'
    )
    
    # Conversation Quality Metrics
    clarity_score = models.FloatField(
        help_text="Score indicating how clear and understandable the responses were (0-10)"
    )
    relevance_score = models.FloatField(
        help_text="Score indicating how well AI stayed on topic (0-10)"
    )
    accuracy_score = models.FloatField(
        help_text="Score indicating factual correctness of responses (0-10)"
    )
    completeness_score = models.FloatField(
        help_text="Score indicating if AI provided complete answers (0-10)"
    )
    
    # Interaction Metrics
    sentiment = models.CharField(
        max_length=20,
        choices=[
            ('positive', 'Positive'),
            ('neutral', 'Neutral'),
            ('negative', 'Negative'),
        ],
        help_text="Overall user sentiment detected in the conversation"
    )
    empathy_score = models.FloatField(
        help_text="Score indicating how empathetically AI responded (0-10)"
    )
    avg_response_time = models.FloatField(
        help_text="Average time between messages in seconds",
        null=True,
        blank=True
    )
    
    # Resolution Metrics
    resolution_status = models.BooleanField(
        help_text="Whether the user's issue was resolved"
    )
    escalation_needed = models.BooleanField(
        help_text="Whether conversation should be escalated to human"
    )
    
    # AI Operations Metrics
    fallback_count = models.IntegerField(
        default=0,
        help_text="Number of times AI used fallback responses"
    )
    
    # Overall Metrics
    overall_score = models.FloatField(
        help_text="Computed overall satisfaction score (0-10)"
    )
    
    # Additional fields
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = "Conversation Analyses"
    
    def __str__(self):
        return f"Analysis for {self.conversation.title} - Score: {self.overall_score:.2f}"
