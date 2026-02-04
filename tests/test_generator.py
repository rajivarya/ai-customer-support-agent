"""
Unit tests for response generation components.
"""
import pytest
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.generator.response_generator import ResponseGenerator
from src.models.enums import Urgency, Topic

class MockLLMClient:
    """Mock LLM client for testing"""
    
    def generate(self, prompt, system_prompt=None, temperature=0.7, max_tokens=800):
        # Generate mock response based on urgency and topic
        if "urgent" in prompt.lower() or "high" in prompt.lower():
            return "I understand this is urgent and I'm prioritizing your request. Our team is working to resolve this immediately."
        elif "billing" in prompt.lower():
            return "Thank you for contacting us about your billing concern. I've reviewed your account and our billing team will investigate this matter."
        elif "password" in prompt.lower() or "account" in prompt.lower():
            return "I can help you reset your password. Please follow these steps: 1. Go to the login page 2. Click 'Forgot Password' 3. Enter your email 4. Check your inbox for reset link."
        elif "feature request" in prompt.lower():
            return "Thank you for your suggestion! We appreciate you taking the time to share your ideas for improving our service."
        else:
            return "Thank you for contacting our support team. I'm here to help resolve your issue."

@pytest.fixture
def mock_llm_client():
    """Mock LLM client for testing"""
    return MockLLMClient()

def test_response_generator_initialization(mock_llm_client):
    """Test response generator initialization"""
    generator = ResponseGenerator(mock_llm_client)
    
    assert generator.llm_client == mock_llm_client

def test_high_urgency_response(mock_llm_client):
    """Test high urgency response generation"""
    generator = ResponseGenerator(mock_llm_client)
    
    email_text = "This is urgent! My account is locked and I can't access anything."
    subject = "URGENT: Account locked"
    urgency = Urgency.HIGH
    topic = Topic.ACCOUNT
    knowledge_articles = ["To reset password: click forgot password link"]
    
    response, tone = generator.generate(email_text, subject, urgency, topic, knowledge_articles)
    
    assert "urgent" in response.lower() or "prioritizing" in response.lower()
    assert tone == "urgent and empathetic"
    assert len(response) > 0

def test_low_urgency_response(mock_llm_client):
    """Test low urgency response generation"""
    generator = ResponseGenerator(mock_llm_client)
    
    email_text = "Would be nice to have a dark mode feature."
    subject = "Feature request"
    urgency = Urgency.LOW
    topic = Topic.FEATURE_REQUEST
    knowledge_articles = ["We accept feature requests through our form"]
    
    response, tone = generator.generate(email_text, subject, urgency, topic, knowledge_articles)
    
    assert "thank you" in response.lower()
    assert tone == "friendly and conversational"
    assert len(response) > 0

def test_billing_response(mock_llm_client):
    """Test billing topic response"""
    generator = ResponseGenerator(mock_llm_client)
    
    email_text = "I was charged twice this month."
    subject = "Duplicate charge"
    urgency = Urgency.MEDIUM
    topic = Topic.BILLING
    knowledge_articles = ["Check for duplicate charges in billing history"]
    
    response, tone = generator.generate(email_text, subject, urgency, topic, knowledge_articles)
    
    assert "billing" in response.lower()
    assert tone == "professional and helpful"
    assert len(response) > 0

def test_account_response(mock_llm_client):
    """Test account topic response"""
    generator = ResponseGenerator(mock_llm_client)
    
    email_text = "I forgot my password and can't log in."
    subject = "Password help"
    urgency = Urgency.MEDIUM
    topic = Topic.ACCOUNT
    knowledge_articles = ["To reset password: 1. Go to login page 2. Click 'Forgot Password' 3. Enter email 4. Check inbox"]
    
    response, tone = generator.generate(email_text, subject, urgency, topic, knowledge_articles)
    
    assert "password" in response.lower()
    assert tone == "professional and helpful"
    assert len(response) > 0

def test_empty_knowledge_articles(mock_llm_client):
    """Test response with no knowledge articles"""
    generator = ResponseGenerator(mock_llm_client)
    
    email_text = "I have a general question."
    subject = "Question"
    urgency = Urgency.MEDIUM
    topic = Topic.TECHNICAL_ISSUE
    knowledge_articles = []
    
    response, tone = generator.generate(email_text, subject, urgency, topic, knowledge_articles)
    
    assert len(response) > 0
    assert "no specific knowledge" in response.lower() or "thank you" in response.lower()

def test_response_cleaning(mock_llm_client):
    """Test response cleaning functionality"""
    generator = ResponseGenerator(mock_llm_client)
    
    # Test cleaning markdown and extra whitespace
    dirty_response = "**This is bold** text\n\n\nwith   extra   spaces"
    cleaned = generator._clean_response(dirty_response)
    
    assert "**" not in cleaned  # Markdown removed
    assert "   " not in cleaned  # Extra spaces removed
    assert cleaned.count('\n') <= 1  # Extra newlines removed

def test_tone_determination():
    """Test tone determination based on urgency"""
    generator = ResponseGenerator(MockLLMClient())
    
    assert generator._determine_tone(Urgency.HIGH) == "urgent and empathetic"
    assert generator._determine_tone(Urgency.MEDIUM) == "professional and helpful"
    assert generator._determine_tone(Urgency.LOW) == "friendly and conversational"

def test_fallback_response():
    """Test fallback response generation"""
    generator = ResponseGenerator(MockLLMClient())
    
    # Test different topics
    account_fallback = generator._generate_fallback_response(Urgency.MEDIUM, Topic.ACCOUNT)
    assert "account issue" in account_fallback.lower()
    
    billing_fallback = generator._generate_fallback_response(Urgency.HIGH, Topic.BILLING)
    assert "billing concern" in billing_fallback.lower()
    
    feature_fallback = generator._generate_fallback_response(Urgency.LOW, Topic.FEATURE_REQUEST)
    assert "suggestion" in feature_fallback.lower()

def test_kb_formatting():
    """Test knowledge base article formatting"""
    generator = ResponseGenerator(MockLLMClient())
    
    articles = [
        "First article content",
        "Second article content",
        "Third article content"
    ]
    
    formatted = generator._format_kb_articles(articles)
    
    assert "Relevant Information:" in formatted
    assert "1. First article content" in formatted
    assert "2. Second article content" in formatted
    assert "3. Third article content" in formatted

def test_empty_kb_formatting():
    """Test formatting with empty knowledge base"""
    generator = ResponseGenerator(MockLLMClient())
    
    formatted = generator._format_kb_articles([])
    
    assert "No specific knowledge base articles" in formatted

if __name__ == "__main__":
    pytest.main([__file__])