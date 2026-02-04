"""
Enhanced urgency classifier with scenario-specific detection.
"""
from typing import Dict, List, Tuple
from ..utils.llm_client import LLMClient
from ..models.enums import Urgency
import re

class EnhancedUrgencyClassifier:
    """Enhanced urgency classifier with specific scenario handling"""
    
    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client
        
        # Scenario-specific urgency patterns
        self.scenario_urgency = {
            'password_reset': Urgency.MEDIUM,
            'export_crash': Urgency.HIGH,
            'double_charge': Urgency.HIGH,
            'dark_mode_request': Urgency.LOW,
            'api_integration': Urgency.HIGH
        }
        
        # Enhanced urgency keywords
        self.urgency_patterns = {
            Urgency.HIGH: {
                'critical': ['urgent', 'emergency', 'critical', 'immediate', 'asap', 'broken', 'crash', 'fail', 'down', 'cannot', 'unable'],
                'billing': ['charged twice', 'double charge', 'overcharge', 'wrong amount', 'dispute', 'refund'],
                'technical': ['504', 'timeout', 'intermittent', 'fails', 'crash', 'error', 'not working'],
                'business': ['production', 'live', 'customers affected', 'revenue', 'business impact']
            },
            Urgency.MEDIUM: {
                'general': ['help', 'support', 'issue', 'problem', 'question', 'how to'],
                'account': ['password', 'login', 'access', 'account'],
                'timing': ['soon', 'today', 'this week']
            },
            Urgency.LOW: {
                'suggestion': ['suggestion', 'feature request', 'improvement', 'feedback', 'idea'],
                'information': ['wondering', 'curious', 'information', 'details'],
                'timing': ['when convenient', 'no rush', 'whenever']
            }
        }
    
    def classify_urgency(self, subject: str, body: str, scenario_type: str = "general") -> Tuple[Urgency, float]:
        """Classify urgency with scenario-specific handling"""
        text = f"{subject} {body}".lower()
        
        # Use scenario-specific urgency if available
        if scenario_type in self.scenario_urgency:
            return self.scenario_urgency[scenario_type], 0.9
        
        # Calculate urgency scores
        urgency_scores = {urgency: 0 for urgency in Urgency}
        
        for urgency, patterns in self.urgency_patterns.items():
            for category, keywords in patterns.items():
                matches = sum(1 for keyword in keywords if keyword in text)
                if matches > 0:
                    # Weight different categories differently
                    if category == 'critical' or category == 'billing':
                        urgency_scores[urgency] += matches * 3
                    elif category == 'technical':
                        urgency_scores[urgency] += matches * 2
                    else:
                        urgency_scores[urgency] += matches
        
        # Find best urgency
        if max(urgency_scores.values()) == 0:
            return Urgency.MEDIUM, 0.5
        
        best_urgency = max(urgency_scores, key=urgency_scores.get)
        confidence = min(urgency_scores[best_urgency] / 10.0, 0.9)
        
        return best_urgency, confidence
    
    def get_urgency_factors(self, subject: str, body: str) -> Dict[str, List[str]]:
        """Get factors that influenced urgency classification"""
        text = f"{subject} {body}".lower()
        factors = {}
        
        for urgency, patterns in self.urgency_patterns.items():
            found_keywords = []
            for category, keywords in patterns.items():
                for keyword in keywords:
                    if keyword in text:
                        found_keywords.append(f"{category}: {keyword}")
            
            if found_keywords:
                factors[urgency.value] = found_keywords
        
        return factors