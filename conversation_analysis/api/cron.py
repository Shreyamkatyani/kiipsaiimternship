"""
Cron job functions for automated conversation analysis
"""
from .models import Conversation, ConversationAnalysis
from .analyzer import ConversationAnalyzer


def analyze_new_conversations():
    """
    Cron job that runs daily to analyze all new conversations
    This function is called by django-crontab at midnight
    """
    # Get all conversations that haven't been analyzed yet
    unanalyzed_conversations = Conversation.objects.filter(is_analyzed=False)
    
    analyzed_count = 0
    error_count = 0
    
    for conversation in unanalyzed_conversations:
        try:
            # Skip conversations without messages
            if not conversation.messages.exists():
                continue
            
            # Perform analysis
            analyzer = ConversationAnalyzer(conversation)
            metrics = analyzer.analyze()
            
            # Calculate overall score
            metrics['overall_score'] = analyzer.calculate_overall_score(metrics)
            
            # Create or update analysis
            ConversationAnalysis.objects.update_or_create(
                conversation=conversation,
                defaults=metrics
            )
            
            # Mark conversation as analyzed
            conversation.is_analyzed = True
            conversation.save()
            
            analyzed_count += 1
            
        except Exception as e:
            error_count += 1
            print(f"Error analyzing conversation {conversation.id}: {str(e)}")
    
    print(f"Cron job completed: {analyzed_count} conversations analyzed, {error_count} errors")
    return f"Analyzed {analyzed_count} conversations"
