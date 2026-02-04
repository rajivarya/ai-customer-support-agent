"""
Unit tests for classification components.
"""
import pytest
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.classifier.urgency_classifier import UrgencyClassifier
from src.classifier.topic_classifier import TopicClassifier
from src.models.enums import Urgency, Topic
from src.utils.llm_client import LLMClient

class MockLLMClient:
    """Mock LLM client for testing"""
    
    def generate_json(self, prompt, system_prompt=None, temperature=0.7):
        # Mock responses based on prompt content
        if "urgency" in prompt.lower():
            if "urgent" in prompt.lower() or "emergency" in prompt.lower():
                return {"urgency": "high", "confidence": 0.9, "reasoning": "Urgent keywords detected"}
            elif "feature request" in prompt.lower() or "suggestion" in prompt.lower():
                return {"urgency": "low", "confidence": 0.8, "reasoning": "Low urgency indicators"}
            else:
                return {"urgency": "medium", "confidence": 0.6, "reasoning": "Standard request"}
        
        elif "topic" in prompt.lower():
            if "password" in prompt.lower() or "login" in prompt.lower():
                return {"topic": "account", "confidence": 0.9, "reasoning": "Account-related keywords"}
            elif "billing" in prompt.lower() or "charge" in prompt.lower():
                return {"topic": "billing", "confidence": 0.9, "reasoning": "Billing keywords"}
            elif "bug" in prompt.lower() or "crash" in prompt.lower():
                return {"topic": "bug", "confidence": 0.8, "reasoning": "Bug indicators"}
            elif "feature" in prompt.lower() or "request" in prompt.lower():
                return {"topic": "feature_request", "confidence": 0.8, "reasoning": "Feature request"}
            else:
                return {"topic": "technical_issue", "confidence": 0.7, "reasoning": "Technical issue"}
        
        return {"confidence": 0.5}

@pytest.fixture
def mock_llm_client():
    """Mock LLM client for testing"""
    return MockLLMClient()

def test_urgency_high_keywords(mock_llm_client):
    """Test that high-urgency keywords are detected"""
    classifier = UrgencyClassifier(mock_llm_client)
    
    # Test high urgency email
    email_text = "This is urgent! I need immediate help with my account."
    subject = "URGENT: Account locked out"
    
    urgency, confidence = classifier.classify(email_text, subject)
    
    assert urgency == Urgency.HIGH
    assert confidence > 0.7

def test_urgency_low_keywords(mock_llm_client):
    """Test that low-urgency keywords are detected"""
    classifier = UrgencyClassifier(mock_llm_client)
    
    # Test low urgency email
    email_text = "I have a feature request for your product."
    subject = "Suggestion for improvement"
    
    urgency, confidence = classifier.classify(email_text, subject)
    
    assert urgency == Urgency.LOW
    assert confidence > 0.7

def test_urgency_medium_default(mock_llm_client):
    """Test medium urgency as default"""
    classifier = UrgencyClassifier(mock_llm_client)
    
    # Test neutral email
    email_text = "I have a question about your service."
    subject = "General inquiry"
    
    urgency, confidence = classifier.classify(email_text, subject)
    
    assert urgency == Urgency.MEDIUM
    assert confidence >= 0.0

def test_topic_billing(mock_llm_client):
    """Test billing topic classification"""
    classifier = TopicClassifier(mock_llm_client)
    
    email_text = "I was charged twice for my subscription this month."
    subject = "Duplicate charge issue"
    
    topic, confidence = classifier.classify(email_text, subject)
    
    assert topic == Topic.BILLING
    assert confidence > 0.7

def test_topic_account(mock_llm_client):
    """Test account topic classification"""
    classifier = TopicClassifier(mock_llm_client)
    
    email_text = "I forgot my password and can't log in to my account."
    subject = "Password reset help"
    
    topic, confidence = classifier.classify(email_text, subject)
    
    assert topic == Topic.ACCOUNT
    assert confidence > 0.7

def test_topic_technical(mock_llm_client):
    """Test technical issue classification"""
    classifier = TopicClassifier(mock_llm_client)
    
    email_text = "Our API integration is failing with 504 timeout errors."
    subject = "API timeout issues"
    
    topic, confidence = classifier.classify(email_text, subject)
    
    assert topic == Topic.TECHNICAL_ISSUE
    assert confidence > 0.7

def test_topic_bug(mock_llm_client):
    """Test bug topic classification"""
    classifier = TopicClassifier(mock_llm_client)
    
    email_text = "The export feature crashes every time I try to use it."
    subject = "Export feature broken"
    
    topic, confidence = classifier.classify(email_text, subject)
    
    assert topic == Topic.BUG
    assert confidence > 0.7

def test_topic_feature_request(mock_llm_client):
    """Test feature request classification"""
    classifier = TopicClassifier(mock_llm_client)
    
    email_text = "Would it be possible to add a dark mode to your app?"
    subject = "Feature request: Dark mode"
    
    topic, confidence = classifier.classify(email_text, subject)
    
    assert topic == Topic.FEATURE_REQUEST
    assert confidence > 0.7

def test_keyword_score_calculation():
    """Test keyword scoring logic"""
    classifier = TopicClassifier(MockLLMClient())
    
    # Test exact match
    text = "password login account authentication"
    keywords = ["password", "login", "account"]
    score = classifier._calculate_keyword_score(text, keywords)
    
    assert score > 0.5  # Should have high score for multiple matches
    
    # Test no match
    text = "billing charge subscription"
    keywords = ["password", "login", "account"]
    score = classifier._calculate_keyword_score(text, keywords)
    
    assert score == 0.0  # Should have zero score for no matches

if __name__ == "__main__":
    pytest.main([__file__])