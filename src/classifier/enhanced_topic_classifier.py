"""
Enhanced topic classifier with improved scenario handling.
"""
from typing import Dict, List, Tuple
from ..utils.llm_client import LLMClient
from ..models.enums import Topic, Urgency
import re

class TopicClassifier:
    """Enhanced topic classifier with specific scenario handling"""
    
    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client
        
        # Enhanced keyword patterns for specific scenarios
        self.topic_keywords = {
            Topic.ACCOUNT: {
                'password': ['password', 'reset', 'login', 'signin', 'credentials', 'access', 'locked', 'forgot'],
                'account': ['account', 'profile', 'settings', 'user', 'registration', 'signup']
            },
            Topic.TECHNICAL_ISSUE: {
                'export': ['export', 'download', 'pdf', 'csv', 'excel', 'file', 'format'],
                'api': ['api', 'integration', '504', 'timeout', 'endpoint', 'webhook', 'connection'],
                'crash': ['crash', 'error', 'bug', 'fail', 'failed', 'broken', 'not working', 'issue'],
                'loading': ['load', 'loading', 'page', 'screen', 'display', 'render', 'appear', 'show'],
                'performance': ['slow', 'lag', 'freeze', 'stuck', 'hang', 'unresponsive', 'delay']
            },
            Topic.BILLING: {
                'payment': ['charged', 'payment', 'billing', 'invoice', 'subscription', 'fee'],
                'refund': ['refund', 'double charge', 'overcharge', 'wrong amount', 'dispute'],
                'transaction': ['transaction', 'transactions', 'charge', 'charged', 'debit', 'credit'],
                'financial': ['reverse', 'cancel', 'void', 'refund', 'money', 'cost', 'price', 'amount'],
                'card': ['card', 'credit card', 'debit card', 'visa', 'mastercard', 'amex', 'discover']
            },
            Topic.FEATURE_REQUEST: {
                'feature': ['feature', 'add', 'improve', 'suggestion', 'enhancement', 'request'],
                'dark_mode': ['dark mode', 'theme', 'ui', 'interface', 'design', 'appearance'],
                'mobile': ['mobile', 'app', 'ios', 'android', 'phone', 'tablet']
            }
        }
        
        # Specific scenario patterns - made more flexible to handle different user expressions
        self.scenario_patterns = {
            'password_reset': {
                'keywords': ['password', 'reset', 'forgot', 'can\'t login'],
                'topic': Topic.ACCOUNT,
                'urgency_hint': 'medium'
            },
            'export_crash': {
                'keywords': ['export', 'crash', 'pdf', 'format', 'not working', 'broken', 'fail'],
                'topic': Topic.TECHNICAL_ISSUE,
                'urgency_hint': 'high'
            },
            'double_charge': {
                'keywords': ['charged twice', 'double charge', 'overcharge', 'subscription'],
                'topic': Topic.BILLING,
                'urgency_hint': 'high'
            },
            'transaction_reversal': {
                'keywords': ['reverse', 'transaction', 'charge', 'payment'],
                'topic': Topic.BILLING,
                'urgency_hint': 'high'
            },
            'card_payment_failed': {
                'keywords': ['card', 'transaction', 'failed', 'payment', 'declined'],
                'topic': Topic.BILLING,
                'urgency_hint': 'high'
            },
            'dark_mode_request': {
                'keywords': ['dark mode', 'mobile app'],  # More specific - requires both dark mode AND mobile app
                'topic': Topic.FEATURE_REQUEST,
                'urgency_hint': 'low'
            },
            'api_integration': {
                'keywords': ['api', 'integration', '504', 'intermittent', 'fails', 'timeout'],
                'topic': Topic.TECHNICAL_ISSUE,
                'urgency_hint': 'high'
            }
        }
    
    def classify_topic(self, subject: str, body: str) -> Tuple[Topic, float]:
        """Classify topic with enhanced scenario detection"""
        text = f"{subject} {body}".lower()
        
        # Check for specific scenarios first
        for scenario_name, scenario_data in self.scenario_patterns.items():
            keyword_count = sum(1 for keyword in scenario_data['keywords'] if keyword in text)
            if keyword_count >= 2:  # Require at least 2 keywords to match
                return scenario_data['topic'], 0.9  # High confidence for specific scenarios
        
        # Fall back to general topic classification
        topic_scores = {}
        
        for topic, keyword_groups in self.topic_keywords.items():
            score = 0
            for group_name, keywords in keyword_groups.items():
                group_score = sum(1 for keyword in keywords if keyword in text)
                score += group_score * 2  # Weight groups more heavily
            topic_scores[topic] = score
        
        if not topic_scores or max(topic_scores.values()) == 0:
            return Topic.BUG, 0.3  # Use BUG as fallback instead of GENERAL
        
        best_topic = max(topic_scores, key=topic_scores.get)
        confidence = min(topic_scores[best_topic] / 10.0, 0.9)  # Normalize to 0-0.9
        
        return best_topic, confidence
    
    def get_scenario_type(self, subject: str, body: str) -> str:
        """Identify specific scenario type for better response handling"""
        text = f"{subject} {body}".lower()
        
        for scenario_name, scenario_data in self.scenario_patterns.items():
            keyword_count = sum(1 for keyword in scenario_data['keywords'] if keyword in text)
            if keyword_count >= 2:
                return scenario_name
        
        return 'general'
    
    def get_urgency_hint(self, subject: str, body: str) -> str:
        """Get urgency hint based on scenario"""
        text = f"{subject} {body}".lower()
        
        for scenario_name, scenario_data in self.scenario_patterns.items():
            keyword_count = sum(1 for keyword in scenario_data['keywords'] if keyword in text)
            if keyword_count >= 2:
                return scenario_data.get('urgency_hint', 'medium')
        
        return 'medium'