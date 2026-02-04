"""
Unit tests for escalation engine components.
"""
import pytest
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.escalation.escalation_engine import EscalationEngine
from src.models.enums import Urgency, Topic, EscalationDecision

def test_escalation_engine_initialization():
    """Test escalation engine initialization"""
    engine = EscalationEngine()
    
    assert len(engine.complexity_indicators) > 0
    assert len(engine.technical_complexity_keywords) > 0

def test_high_urgency_billing_escalation():
    """Test that high urgency billing issues are always escalated"""
    engine = EscalationEngine()
    
    decision, reason = engine.decide(
        urgency=Urgency.HIGH,
        topic=Topic.BILLING,
        urgency_confidence=0.9,
        topic_confidence=0.9,
        knowledge_relevance=0.8,
        email_text="I was charged twice and need immediate refund"
    )
    
    assert decision == EscalationDecision.ESCALATE_TO_HUMAN
    assert "billing issue requires human review" in reason.lower()

def test_low_confidence_escalation():
    """Test escalation when topic confidence is low"""
    engine = EscalationEngine()
    
    decision, reason = engine.decide(
        urgency=Urgency.MEDIUM,
        topic=Topic.TECHNICAL_ISSUE,
        urgency_confidence=0.8,
        topic_confidence=0.3,  # Low confidence
        knowledge_relevance=0.7,
        email_text="Some technical question"
    )
    
    assert decision == EscalationDecision.ESCALATE_TO_HUMAN
    assert "low topic classification confidence" in reason.lower()

def test_low_knowledge_relevance_escalation():
    """Test escalation when knowledge relevance is low"""
    engine = EscalationEngine()
    
    decision, reason = engine.decide(
        urgency=Urgency.MEDIUM,
        topic=Topic.TECHNICAL_ISSUE,
        urgency_confidence=0.8,
        topic_confidence=0.8,
        knowledge_relevance=0.3,  # Low relevance
        email_text="Complex technical issue"
    )
    
    assert decision == EscalationDecision.ESCALATE_TO_HUMAN
    assert "no relevant knowledge base articles" in reason.lower()

def test_high_urgency_always_escalates():
    """Test that high urgency issues always escalate"""
    engine = EscalationEngine()
    
    decision, reason = engine.decide(
        urgency=Urgency.HIGH,
        topic=Topic.ACCOUNT,
        urgency_confidence=0.8,
        topic_confidence=0.8,
        knowledge_relevance=0.8,
        email_text="Urgent account issue"
    )
    
    assert decision == EscalationDecision.ESCALATE_TO_HUMAN
    assert "high-urgency issues require human" in reason.lower()

def test_complex_technical_escalation():
    """Test escalation for complex technical issues"""
    engine = EscalationEngine()
    
    decision, reason = engine.decide(
        urgency=Urgency.MEDIUM,
        topic=Topic.TECHNICAL_ISSUE,
        urgency_confidence=0.8,
        topic_confidence=0.8,
        knowledge_relevance=0.7,
        email_text="Our API integration with endpoint /v2/users is failing intermittently with 504 timeout errors in production"
    )
    
    assert decision == EscalationDecision.ESCALATE_TO_HUMAN
    assert "complex technical issue" in reason.lower()

def test_safe_auto_reply_conditions():
    """Test conditions for safe auto-reply"""
    engine = EscalationEngine()
    
    decision, reason = engine.decide(
        urgency=Urgency.LOW,
        topic=Topic.ACCOUNT,
        urgency_confidence=0.9,
        topic_confidence=0.9,
        knowledge_relevance=0.8,
        email_text="Simple password reset question"
    )
    
    assert decision == EscalationDecision.AUTO_REPLY
    assert "well-understood topic" in reason.lower()

def test_medium_account_auto_reply():
    """Test auto-reply for medium urgency account issues"""
    engine = EscalationEngine()
    
    decision, reason = engine.decide(
        urgency=Urgency.MEDIUM,
        topic=Topic.ACCOUNT,
        urgency_confidence=0.8,
        topic_confidence=0.8,
        knowledge_relevance=0.7,
        email_text="Account login question"
    )
    
    assert decision == EscalationDecision.AUTO_REPLY

def test_default_escalation():
    """Test default escalation for safety"""
    engine = EscalationEngine()
    
    decision, reason = engine.decide(
        urgency=Urgency.MEDIUM,
        topic=Topic.TECHNICAL_ISSUE,
        urgency_confidence=0.6,
        topic_confidence=0.6,
        knowledge_relevance=0.6,
        email_text="Some technical question"
    )
    
    assert decision == EscalationDecision.ESCALATE_TO_HUMAN
    assert "defaulting to human review" in reason.lower()

def test_complexity_indicators_detection():
    """Test detection of complexity indicators"""
    engine = EscalationEngine()
    
    # Test API endpoint mention
    complex_text = "Our API integration with endpoint /v2/users is failing"
    assert engine._detect_complexity_indicators(complex_text) == True
    
    # Test intermittent issues
    intermittent_text = "The service sometimes works and sometimes fails"
    assert engine._detect_complexity_indicators(intermittent_text) == True
    
    # Test multiple error codes
    error_text = "Getting 500 and 504 errors intermittently"
    assert engine._detect_complexity_indicators(error_text) == True
    
    # Test simple text
    simple_text = "I need help with my password"
    assert engine._detect_complexity_indicators(simple_text) == False

def test_escalation_priority():
    """Test escalation priority determination"""
    engine = EscalationEngine()
    
    # High urgency billing should be critical
    priority = engine.get_escalation_priority(Urgency.HIGH, Topic.BILLING)
    assert priority == "CRITICAL"
    
    # High urgency technical should be high
    priority = engine.get_escalation_priority(Urgency.HIGH, Topic.TECHNICAL_ISSUE)
    assert priority == "HIGH"
    
    # Low urgency should be low
    priority = engine.get_escalation_priority(Urgency.LOW, Topic.ACCOUNT)
    assert priority == "LOW"

def test_escalation_routing():
    """Test escalation routing determination"""
    engine = EscalationEngine()
    
    # Billing should route to billing team
    routing = engine.get_escalation_routing(Topic.BILLING)
    assert "Billing Team" in routing
    
    # Technical should route to engineering
    routing = engine.get_escalation_routing(Topic.TECHNICAL_ISSUE)
    assert "Engineering" in routing
    
    # Account should route to account management
    routing = engine.get_escalation_routing(Topic.ACCOUNT)
    assert "Account Management" in routing

if __name__ == "__main__":
    pytest.main([__file__])