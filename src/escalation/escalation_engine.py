"""
Escalation decision logic: auto-reply vs human intervention.
"""
from typing import Tuple, Optional
import re
from ..models.enums import Urgency, Topic, EscalationDecision

class EscalationEngine:
    """Determines whether to auto-reply or escalate to human"""
    
    def __init__(self):
        # Complex technical indicators that suggest human expertise needed
        self.complexity_indicators = [
            r'\bapi\b.*\bendpoint\b',  # API endpoint mentions
            r'\b\d{3}\b.*\berror\b',   # Error codes with context
            r'\bintegration\b.*\bfail\b',  # Integration failures
            r'\bintermittent\b',       # Intermittent issues
            r'\bsometimes\b.*\bworks?\b',  # Sometimes works patterns
            r'\brandom\b',             # Random behavior
            r'\btimeout\b.*\b30\b',    # Specific timeout values
            r'\bssl\b.*\bcert\b',      # SSL certificate issues
            r'\bcors\b',               # CORS issues
        ]
        
        # Keywords indicating complex technical issues
        self.technical_complexity_keywords = [
            "production", "deploy", "server", "database", "infrastructure",
            "load balancer", "cdn", "cache", "middleware", "microservices"
        ]
    
    def decide(
        self,
        urgency: Urgency,
        topic: Topic,
        urgency_confidence: float,
        topic_confidence: float,
        knowledge_relevance: float,
        email_text: str
    ) -> Tuple[EscalationDecision, str]:
        """
        Decide escalation based on clear rule hierarchy.
        
        Decision tree:
        1. HIGH urgency + BILLING → ESCALATE (critical financial issues)
        2. Topic confidence < 0.5 → ESCALATE (unclear what customer needs)
        3. Knowledge relevance < 0.5 → ESCALATE (no good answer available)
        4. HIGH urgency + any topic → ESCALATE (humans handle urgent issues)
        5. TECHNICAL_ISSUE + complex indicators → ESCALATE (needs engineering)
        6. LOW urgency + high confidence (>0.8) → AUTO_REPLY (safe to automate)
        7. Default: ESCALATE (err on side of caution)
        
        Args:
            urgency: Classified urgency level
            topic: Classified topic
            urgency_confidence: Confidence in urgency classification
            topic_confidence: Confidence in topic classification
            knowledge_relevance: Relevance of retrieved knowledge
            email_text: Original email for additional checks
            
        Returns:
            Tuple of (EscalationDecision, reason_string)
        """
        # Rule 1: Always escalate high-urgency billing issues
        if urgency == Urgency.HIGH and topic == Topic.BILLING:
            return EscalationDecision.ESCALATE_TO_HUMAN, "High-urgency billing issue requires human review"
        
        # Rule 2: Escalate if classification confidence is low
        if topic_confidence < 0.5:
            return EscalationDecision.ESCALATE_TO_HUMAN, f"Low topic classification confidence ({topic_confidence:.2f})"
        
        # Rule 3: Escalate if no relevant knowledge found
        if knowledge_relevance < 0.5:
            return EscalationDecision.ESCALATE_TO_HUMAN, f"No relevant knowledge base articles found (score: {knowledge_relevance:.2f})"
        
        # Rule 4: High urgency issues generally need human attention
        if urgency == Urgency.HIGH:
            return EscalationDecision.ESCALATE_TO_HUMAN, "High-urgency issues require human intervention"
        
        # Rule 5: Complex technical issues need engineering expertise
        if topic == Topic.TECHNICAL_ISSUE and self._detect_complexity_indicators(email_text):
            return EscalationDecision.ESCALATE_TO_HUMAN, "Complex technical issue requires engineering expertise"
        
        # Rule 6: Safe auto-reply cases - low urgency with high confidence
        if (urgency == Urgency.LOW and 
            topic_confidence > 0.8 and 
            knowledge_relevance > 0.7 and
            topic in [Topic.ACCOUNT, Topic.FEATURE_REQUEST]):
            return EscalationDecision.AUTO_REPLY, "Low-urgency, well-understood topic with high confidence"
        
        # Rule 7: Medium urgency technical issues with good knowledge can be auto-replied
        if (urgency == Urgency.MEDIUM and 
            topic == Topic.ACCOUNT and 
            topic_confidence > 0.7 and 
            knowledge_relevance > 0.6):
            return EscalationDecision.AUTO_REPLY, "Standard account issue with good knowledge base coverage"
        
        # Rule 8: Default to escalation for safety
        return EscalationDecision.ESCALATE_TO_HUMAN, "Defaulting to human review for safety"
    
    def _detect_complexity_indicators(self, email_text: str) -> bool:
        """Detect if email indicates complex technical issue"""
        email_lower = email_text.lower()
        
        # Check regex patterns for complexity
        for pattern in self.complexity_indicators:
            if re.search(pattern, email_lower):
                return True
        
        # Check for technical complexity keywords
        for keyword in self.technical_complexity_keywords:
            if keyword in email_lower:
                return True
        
        # Check for multiple error codes (indicates complex issue)
        error_codes = re.findall(r'\b[1-5]\d{2}\b', email_lower)
        if len(error_codes) > 1:
            return True
        
        # Check for long technical descriptions (over 200 words suggests complexity)
        word_count = len(email_lower.split())
        if word_count > 200:
            return True
        
        return False
    
    def get_escalation_priority(self, urgency: Urgency, topic: Topic) -> str:
        """Get escalation priority level for human agents"""
        if urgency == Urgency.HIGH:
            if topic == Topic.BILLING:
                return "CRITICAL"
            elif topic == Topic.TECHNICAL_ISSUE:
                return "HIGH"
            else:
                return "HIGH"
        elif urgency == Urgency.MEDIUM:
            if topic == Topic.BILLING:
                return "HIGH"
            elif topic == Topic.TECHNICAL_ISSUE:
                return "MEDIUM"
            else:
                return "MEDIUM"
        else:  # LOW urgency
            return "LOW"
    
    def get_escalation_routing(self, topic: Topic) -> str:
        """Get routing destination for escalated tickets"""
        routing_map = {
            Topic.BILLING: "Billing Team",
            Topic.TECHNICAL_ISSUE: "Engineering/Technical Support",
            Topic.BUG: "Quality Assurance/Engineering",
            Topic.ACCOUNT: "Account Management Team",
            Topic.FEATURE_REQUEST: "Product Team"
        }
        return routing_map.get(topic, "General Support")