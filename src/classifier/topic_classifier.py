"""
Topic classification using keyword matching + LLM.
"""
from typing import Tuple, List
import re
from ..models.enums import Topic
from ..utils.llm_client import LLMClient

class TopicClassifier:
    """Classifies email topic/category"""
    
    # Topic keyword mappings for rule-based classification
    TOPIC_KEYWORDS = {
        Topic.ACCOUNT: [
            "password", "login", "sign in", "reset", "account",
            "username", "authentication", "2fa", "two-factor", "access"
        ],
        Topic.BILLING: [
            "billing", "charge", "payment", "invoice", "subscription",
            "refund", "credit card", "plan", "pricing", "cost", "paid"
        ],
        Topic.BUG: [
            "bug", "error", "crash", "broken", "not working",
            "issue", "problem", "glitch", "fails", "defect"
        ],
        Topic.FEATURE_REQUEST: [
            "feature", "add", "request", "would like", "can you",
            "suggestion", "enhancement", "improvement", "wish", "idea"
        ],
        Topic.TECHNICAL_ISSUE: [
            "api", "integration", "timeout", "504", "500",
            "connection", "latency", "performance", "ssl", "cors",
            "endpoint", "technical", "system"
        ]
    }
    
    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client
    
    def classify(self, email_text: str, subject: str) -> Tuple[Topic, float]:
        """
        Classify topic using hybrid approach.
        
        Decision logic:
        1. Check keyword matches for each topic
        2. Calculate keyword match scores
        3. Use LLM for final classification with context
        4. Return highest-confidence topic
        
        Args:
            email_text: Cleaned email body
            subject: Email subject line
            
        Returns:
            Tuple of (Topic, confidence score 0-1)
        """
        # Combine subject and body for analysis
        full_text = f"{subject} {email_text}".lower()
        
        # Step 1: Rule-based keyword scoring
        topic_scores = {}
        for topic, keywords in self.TOPIC_KEYWORDS.items():
            score = self._calculate_keyword_score(full_text, keywords)
            topic_scores[topic] = score
        
        # Get best rule-based match
        rule_topic = max(topic_scores, key=topic_scores.get)
        rule_confidence = topic_scores[rule_topic]
        
        # Step 2: LLM-based classification for confirmation
        try:
            llm_topic, llm_confidence = self._llm_classification(subject, email_text)
            
            # Step 3: Combine results
            # If rule-based confidence is high (>0.7) and matches LLM, use it
            # Otherwise, trust LLM more for nuanced understanding
            if rule_confidence > 0.7 and rule_topic == llm_topic:
                final_topic = rule_topic
                final_confidence = max(rule_confidence, llm_confidence)
            else:
                final_topic = llm_topic
                final_confidence = llm_confidence
                
        except Exception as e:
            # Fallback to rule-based if LLM fails
            print(f"LLM topic classification failed, using rule-based: {e}")
            final_topic = rule_topic
            final_confidence = rule_confidence
        
        return final_topic, final_confidence
    
    def _calculate_keyword_score(self, text: str, keywords: List[str]) -> float:
        """Calculate keyword match score for a topic"""
        if not keywords:
            return 0.0
        
        # Count exact keyword matches
        exact_matches = sum(1 for keyword in keywords if keyword in text)
        
        # Count partial word matches (for compound terms)
        partial_matches = 0
        for keyword in keywords:
            words = keyword.split()
            if len(words) > 1:  # Multi-word keyword
                if all(word in text for word in words):
                    partial_matches += 0.5  # Weight partial matches lower
        
        total_matches = exact_matches + partial_matches
        
        # Normalize score (0-1 range)
        # Higher weight for exact matches, cap at reasonable maximum
        normalized_score = min(total_matches / len(keywords), 1.0)
        
        # Boost score if keywords appear in subject (higher importance)
        subject_boost = 0.2 if any(keyword in text[:100] for keyword in keywords) else 0.0
        
        return min(normalized_score + subject_boost, 1.0)
    
    def _llm_classification(self, subject: str, email_text: str) -> Tuple[Topic, float]:
        """LLM-based topic classification"""
        prompt = f"""
        Analyze this customer support email and classify the main topic.
        
        Email Subject: {subject}
        Email Body: {email_text}
        
        Classify into one of these categories:
        - ACCOUNT: Login, password, authentication, access issues
        - BILLING: Payments, charges, subscriptions, refunds, pricing
        - BUG: Software defects, crashes, errors, things not working
        - FEATURE_REQUEST: Suggestions for new features, enhancements
        - TECHNICAL_ISSUE: API problems, integration issues, performance
        
        Consider the primary issue the customer is facing. If multiple topics are mentioned,
        focus on the main problem that needs to be resolved.
        
        Output JSON: {{"topic": "account|billing|bug|feature_request|technical_issue", "confidence": 0.0-1.0, "reasoning": "..."}}
        """
        
        try:
            response = self.llm_client.generate_json(prompt, temperature=0.3)
            topic_str = response.get('topic', 'technical_issue').lower()
            confidence = float(response.get('confidence', 0.5))
            
            # Map string to enum
            topic_map = {
                'account': Topic.ACCOUNT,
                'billing': Topic.BILLING,
                'bug': Topic.BUG,
                'feature_request': Topic.FEATURE_REQUEST,
                'technical_issue': Topic.TECHNICAL_ISSUE
            }
            topic = topic_map.get(topic_str, Topic.TECHNICAL_ISSUE)
            
            return topic, min(max(confidence, 0.0), 1.0)  # Ensure confidence is in valid range
            
        except Exception as e:
            print(f"LLM topic classification error: {e}")
            return Topic.TECHNICAL_ISSUE, 0.5