"""
Post-conversation analysis engine
Analyzes chat conversations and computes multiple metrics
"""
import os
import random
from textblob import TextBlob
from typing import List, Dict
from .models import Conversation, Message


class ConversationAnalyzer:
    """Analyzes conversations and generates comprehensive metrics"""
    
    FALLBACK_PHRASES = [
        "i don't know",
        "i'm not sure",
        "i cannot help",
        "i can't assist",
        "i apologize",
        "sorry, i don't",
        "unfortunately, i",
    ]
    
    def __init__(self, conversation: Conversation):
        self.conversation = conversation
        self.messages = list(conversation.messages.all())
        self.user_messages = [m for m in self.messages if m.sender == 'user']
        self.ai_messages = [m for m in self.messages if m.sender == 'ai']
    
    def analyze(self) -> Dict[str, any]:
        """Perform comprehensive analysis and return all metrics"""
        return {
            'clarity_score': self.calculate_clarity_score(),
            'relevance_score': self.calculate_relevance_score(),
            'accuracy_score': self.calculate_accuracy_score(),
            'completeness_score': self.calculate_completeness_score(),
            'sentiment': self.detect_sentiment(),
            'empathy_score': self.calculate_empathy_score(),
            'avg_response_time': self.calculate_avg_response_time(),
            'resolution_status': self.determine_resolution_status(),
            'escalation_needed': self.determine_escalation_need(),
            'fallback_count': self.count_fallback_responses(),
            'overall_score': 0  # Will be calculated after other scores
        }
    
    def calculate_clarity_score(self) -> float:
        """
        Calculate clarity score based on message length and complexity
        Simple, well-structured messages score higher
        """
        if not self.ai_messages:
            return 5.0
        
        total_score = 0
        for message in self.ai_messages:
            words = message.text.split()
            word_count = len(words)
            
            # Optimal message length: 10-50 words
            if 10 <= word_count <= 50:
                length_score = 10
            elif word_count < 10:
                length_score = 7
            else:
                length_score = max(5, 10 - (word_count - 50) / 20)
            
            # Check for clear structure (sentences, punctuation)
            sentence_count = message.text.count('.') + message.text.count('?') + message.text.count('!')
            structure_score = min(10, sentence_count * 2)
            
            total_score += (length_score + structure_score) / 2
        
        return round(total_score / len(self.ai_messages), 2)
    
    def calculate_relevance_score(self) -> float:
        """
        Calculate relevance by checking topic consistency
        Uses keyword overlap between user and AI messages
        """
        if not self.user_messages or not self.ai_messages:
            return 5.0
        
        # Extract keywords from user messages
        user_keywords = set()
        for msg in self.user_messages:
            words = msg.text.lower().split()
            # Filter out common words
            keywords = [w for w in words if len(w) > 3]
            user_keywords.update(keywords)
        
        # Check how many user keywords appear in AI responses
        relevance_scores = []
        for ai_msg in self.ai_messages:
            ai_text_lower = ai_msg.text.lower()
            matching_keywords = sum(1 for keyword in user_keywords if keyword in ai_text_lower)
            
            if user_keywords:
                score = min(10, (matching_keywords / len(user_keywords)) * 15)
            else:
                score = 5.0
            
            relevance_scores.append(score)
        
        return round(sum(relevance_scores) / len(relevance_scores), 2) if relevance_scores else 5.0
    
    def calculate_accuracy_score(self) -> float:
        """
        Estimate accuracy based on confidence indicators
        Looks for hedging language and assertive statements
        """
        if not self.ai_messages:
            return 5.0
        
        confidence_indicators = ['definitely', 'certainly', 'absolutely', 'confirmed', 'exactly']
        hedging_indicators = ['maybe', 'perhaps', 'possibly', 'might', 'could be']
        
        total_score = 0
        for message in self.ai_messages:
            text_lower = message.text.lower()
            
            confidence_count = sum(1 for ind in confidence_indicators if ind in text_lower)
            hedging_count = sum(1 for ind in hedging_indicators if ind in text_lower)
            
            # Higher confidence = higher accuracy score
            score = 7 + confidence_count - hedging_count
            score = max(0, min(10, score))
            
            total_score += score
        
        return round(total_score / len(self.ai_messages), 2)
    
    def calculate_completeness_score(self) -> float:
        """
        Calculate completeness based on answer thoroughness
        Checks if AI provided detailed responses
        """
        if not self.ai_messages:
            return 5.0
        
        total_score = 0
        for message in self.ai_messages:
            word_count = len(message.text.split())
            
            # More detailed answers indicate completeness
            if word_count > 50:
                score = 9
            elif word_count > 30:
                score = 8
            elif word_count > 15:
                score = 7
            else:
                score = 5
            
            # Check for structured information (lists, numbers)
            if any(char in message.text for char in ['1.', '2.', '-', '•']):
                score = min(10, score + 1)
            
            total_score += score
        
        return round(total_score / len(self.ai_messages), 2)
    
    def detect_sentiment(self) -> str:
        """
        Detect overall user sentiment using TextBlob
        Returns: positive, neutral, or negative
        """
        if not self.user_messages:
            return 'neutral'
        
        total_polarity = 0
        for message in self.user_messages:
            blob = TextBlob(message.text)
            total_polarity += blob.sentiment.polarity
        
        avg_polarity = total_polarity / len(self.user_messages)
        
        if avg_polarity > 0.1:
            return 'positive'
        elif avg_polarity < -0.1:
            return 'negative'
        else:
            return 'neutral'
    
    def calculate_empathy_score(self) -> float:
        """
        Calculate empathy score based on empathetic language
        Looks for understanding, acknowledgment, and supportive phrases
        """
        if not self.ai_messages:
            return 5.0
        
        empathy_phrases = [
            'understand', 'sorry', 'apologize', 'help you',
            'i see', 'that must', 'appreciate', 'thank you',
            'happy to', 'glad to', 'here for you'
        ]
        
        total_score = 0
        for message in self.ai_messages:
            text_lower = message.text.lower()
            empathy_count = sum(1 for phrase in empathy_phrases if phrase in text_lower)
            
            score = min(10, 5 + empathy_count * 1.5)
            total_score += score
        
        return round(total_score / len(self.ai_messages), 2)
    
    def calculate_avg_response_time(self) -> float:
        """
        Calculate average response time (mock implementation)
        Returns average in seconds
        """
        # Mock implementation: generate realistic response times
        # In real scenario, would use actual timestamp differences
        num_exchanges = min(len(self.user_messages), len(self.ai_messages))
        
        if num_exchanges == 0:
            return 0.0
        
        # Simulate realistic response times (2-30 seconds)
        mock_times = [random.uniform(2.0, 30.0) for _ in range(num_exchanges)]
        return round(sum(mock_times) / len(mock_times), 2)
    
    def determine_resolution_status(self) -> bool:
        """
        Determine if the issue was resolved
        Looks for positive closure indicators
        """
        if not self.messages:
            return False
        
        resolution_indicators = [
            'resolved', 'fixed', 'solved', 'thank you', 'thanks',
            'perfect', 'great', 'excellent', 'wonderful', 'helped'
        ]
        
        # Check last few messages for resolution indicators
        last_messages = self.messages[-3:] if len(self.messages) >= 3 else self.messages
        
        for message in last_messages:
            text_lower = message.text.lower()
            if any(indicator in text_lower for indicator in resolution_indicators):
                return True
        
        # Also check if AI confirmed resolution
        for ai_msg in self.ai_messages[-2:]:
            if 'resolved' in ai_msg.text.lower() or 'help' in ai_msg.text.lower():
                return True
        
        return False
    
    def determine_escalation_need(self) -> bool:
        """
        Determine if conversation should be escalated to human
        Based on negative sentiment, unresolved issues, and fallbacks
        """
        sentiment = self.detect_sentiment()
        resolved = self.determine_resolution_status()
        fallback_count = self.count_fallback_responses()
        
        # Escalate if:
        # - Negative sentiment
        # - Not resolved
        # - Multiple fallback responses (3+)
        if sentiment == 'negative':
            return True
        
        if not resolved and len(self.user_messages) > 3:
            return True
        
        if fallback_count >= 3:
            return True
        
        return False
    
    def count_fallback_responses(self) -> int:
        """
        Count how many times AI used fallback responses
        """
        fallback_count = 0
        
        for message in self.ai_messages:
            text_lower = message.text.lower()
            if any(phrase in text_lower for phrase in self.FALLBACK_PHRASES):
                fallback_count += 1
        
        return fallback_count
    
    def calculate_overall_score(self, metrics: Dict) -> float:
        """
        Calculate weighted overall satisfaction score
        Combines key metrics with appropriate weights
        """
        weights = {
            'clarity_score': 0.15,
            'relevance_score': 0.15,
            'accuracy_score': 0.15,
            'completeness_score': 0.15,
            'empathy_score': 0.15,
        }
        
        score = 0
        for metric, weight in weights.items():
            score += metrics[metric] * weight
        
        # Add bonus/penalty based on resolution
        if metrics['resolution_status']:
            score += 1.5
        
        # Penalty for escalation need
        if metrics['escalation_needed']:
            score -= 1.0
        
        # Penalty for fallbacks
        score -= min(2.0, metrics['fallback_count'] * 0.5)
        
        # Sentiment impact
        if metrics['sentiment'] == 'positive':
            score += 1.0
        elif metrics['sentiment'] == 'negative':
            score -= 1.0
        
        # Normalize to 0-10 range
        score = max(0, min(10, score))
        
        return round(score, 2)
