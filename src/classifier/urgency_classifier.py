"""
Urgency classification using rule-based logic + LLM scoring.
"""
from typing import Tuple
import re
from ..models.enums import Urgency
from ..utils.llm_client import LLMClient

class UrgencyClassifier:
    """Classifies email urgency level"""
    
    # Keywords that indicate high urgency
    HIGH_URGENCY_KEYWORDS = [
        "urgent", "emergency", "critical", "immediately", "asap",
        "charged twice", "can't access", "locked out", "data loss",
        "security", "breach", "down", "outage", "not working", "blocking"
    ]
    
    # Keywords that indicate low urgency
    LOW_URGENCY_KEYWORDS = [
        "feature request", "suggestion", "would be nice",
        "curious", "wondering", "feedback", "idea", "when you have time"
    ]
    
    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client
    
    def classify(self, email_text: str, subject: str) -> Tuple[Urgency, float]:
        """
        Classify urgency using hybrid approach:
        1. Rule-based keyword matching (fast, deterministic)
        2. LLM-based contextual analysis (accurate, handles nuance)
        
        Decision logic:
        - If HIGH_URGENCY_KEYWORDS found → likely HIGH
        - If LOW_URGENCY_KEYWORDS found → likely LOW
        - Use LLM to confirm and handle edge cases
        
        Args:
            email_text: Cleaned email body
            subject: Email subject line
            
        Returns:
            Tuple of (Urgency level, confidence score 0-1)
        """
        # Combine subject and body for analysis
        full_text = f"{subject} {email_text}".lower()
        
        # Step 1: Rule-based initial assessment
        rule_based_urgency, rule_confidence = self._rule_based_classification(full_text)
        
        # Step 2: LLM-based confirmation with prompt
        try:
            llm_urgency, llm_confidence = self._llm_classification(subject, email_text)
            
            # Step 3: Combine rule-based + LLM results
            # Weight LLM higher for nuanced cases, rules higher for clear indicators
            if rule_confidence > 0.8:  # Strong rule-based signal
                final_urgency = rule_based_urgency
                final_confidence = max(rule_confidence, llm_confidence)
            else:  # Trust LLM more for ambiguous cases
                final_urgency = llm_urgency
                final_confidence = llm_confidence
                
        except Exception as e:
            # Fallback to rule-based if LLM fails
            print(f"LLM classification failed, using rule-based: {e}")
            final_urgency = rule_based_urgency
            final_confidence = rule_confidence
        
        return final_urgency, final_confidence
    
    def _rule_based_classification(self, text: str) -> Tuple[Urgency, float]:
        """Rule-based urgency classification"""
        high_count = sum(1 for keyword in self.HIGH_URGENCY_KEYWORDS if keyword in text)
        low_count = sum(1 for keyword in self.LOW_URGENCY_KEYWORDS if keyword in text)
        
        if high_count >= 2:
            return Urgency.HIGH, 0.9
        elif high_count >= 1:
            return Urgency.HIGH, 0.7
        elif low_count >= 2:
            return Urgency.LOW, 0.9
        elif low_count >= 1:
            return Urgency.LOW, 0.7
        else:
            return Urgency.MEDIUM, 0.5  # Default to medium when unclear
    
    def _llm_classification(self, subject: str, email_text: str) -> Tuple[Urgency, float]:
        """LLM-based urgency classification"""
        prompt = f"""
        Analyze this customer support email and classify urgency.
        
        Email Subject: {subject}
        Email Body: {email_text}
        
        Classify as:
        - HIGH: Immediate business impact, security issues, payment failures, system down, blocking work
        - MEDIUM: Account issues, bugs affecting work, billing questions, non-critical technical problems
        - LOW: General questions, feature requests, minor issues, feedback, suggestions
        
        Consider:
        1. Business impact (is work blocked?)
        2. Financial impact (payment issues, charges)
        3. Security concerns
        4. System availability
        5. Customer frustration level
        
        Output JSON: {{"urgency": "high|medium|low", "confidence": 0.0-1.0, "reasoning": "..."}}
        """
        
        try:
            response = self.llm_client.generate_json(prompt, temperature=0.3)
            urgency_str = response.get('urgency', 'medium').lower()
            confidence = float(response.get('confidence', 0.5))
            
            # Validate urgency value
            urgency_map = {'high': Urgency.HIGH, 'medium': Urgency.MEDIUM, 'low': Urgency.LOW}
            urgency = urgency_map.get(urgency_str, Urgency.MEDIUM)
            
            return urgency, min(max(confidence, 0.0), 1.0)  # Ensure confidence is in valid range
            
        except Exception as e:
            print(f"LLM classification error: {e}")
            return Urgency.MEDIUM, 0.5