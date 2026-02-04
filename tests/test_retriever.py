"""
Unit tests for knowledge retrieval components.
"""
import pytest
import sys
import json
import tempfile
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.retriever.knowledge_retriever import KnowledgeRetriever

@pytest.fixture
def temp_knowledge_base():
    """Create a temporary knowledge base for testing"""
    kb_data = {
        "articles": [
            {
                "id": "test_001",
                "topic": "account",
                "title": "Password Reset Guide",
                "content": "To reset your password, click 'Forgot Password' and follow the instructions.",
                "keywords": ["password", "reset", "login"]
            },
            {
                "id": "test_002", 
                "topic": "billing",
                "title": "Billing Questions",
                "content": "For billing issues, contact our support team with your invoice number.",
                "keywords": ["billing", "charge", "invoice"]
            },
            {
                "id": "test_003",
                "topic": "technical",
                "title": "API Troubleshooting",
                "content": "Check your API key and endpoint configuration if requests are failing.",
                "keywords": ["api", "endpoint", "configuration"]
            }
        ]
    }
    
    # Create temporary file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(kb_data, f)
        temp_path = f.name
    
    yield temp_path
    
    # Cleanup
    Path(temp_path).unlink()

def test_knowledge_retriever_initialization(temp_knowledge_base):
    """Test knowledge retriever initialization"""
    retriever = KnowledgeRetriever(kb_path=temp_knowledge_base, use_embeddings=False)
    
    assert len(retriever.articles) == 3
    assert retriever.use_embeddings == False
    assert all('id' in article and 'topic' in article for article in retriever.articles)

def test_topic_filtering(temp_knowledge_base):
    """Test filtering articles by topic"""
    retriever = KnowledgeRetriever(kb_path=temp_knowledge_base, use_embeddings=False)
    
    # Test account topic
    account_articles = [a for a in retriever.articles if a['topic'] == 'account']
    assert len(account_articles) == 1
    assert account_articles[0]['id'] == 'test_001'
    
    # Test billing topic
    billing_articles = [a for a in retriever.articles if a['topic'] == 'billing']
    assert len(billing_articles) == 1
    assert billing_articles[0]['id'] == 'test_002'

def test_keyword_search(temp_knowledge_base):
    """Test keyword-based search"""
    retriever = KnowledgeRetriever(kb_path=temp_knowledge_base, use_embeddings=False)
    
    # Test search for password-related content
    email_text = "I forgot my password and need to reset my login"
    topic = "account"
    
    articles, relevance = retriever.retrieve(email_text, topic, top_k=2)
    
    assert len(articles) > 0
    assert relevance > 0.0
    assert any("password" in article.lower() for article in articles)

def test_keyword_scoring(temp_knowledge_base):
    """Test keyword scoring logic"""
    retriever = KnowledgeRetriever(kb_path=temp_knowledge_base, use_embeddings=False)
    
    article = retriever.articles[0]  # Password reset article
    email_text = "I need help with my password and login"
    
    score = retriever._keyword_score(email_text, article)
    
    assert score > 0.0  # Should have some match
    assert score <= 1.0  # Should not exceed 1.0

def test_no_matching_topic(temp_knowledge_base):
    """Test behavior when no articles match the topic"""
    retriever = KnowledgeRetriever(kb_path=temp_knowledge_base, use_embeddings=False)
    
    email_text = "Some random question"
    topic = "nonexistent_topic"
    
    articles, relevance = retriever.retrieve(email_text, topic)
    
    assert len(articles) == 0
    assert relevance == 0.0

def test_multiple_articles_retrieval(temp_knowledge_base):
    """Test retrieving multiple articles"""
    retriever = KnowledgeRetriever(kb_path=temp_knowledge_base, use_embeddings=False)
    
    # Add more articles to same topic for testing
    retriever.articles.append({
        "id": "test_004",
        "topic": "account",
        "title": "Account Security",
        "content": "Enable two-factor authentication for better security.",
        "keywords": ["security", "2fa", "authentication"]
    })
    
    email_text = "account security and password help"
    topic = "account"
    
    articles, relevance = retriever.retrieve(email_text, topic, top_k=2)
    
    assert len(articles) <= 2  # Should not exceed top_k
    assert relevance > 0.0

def test_title_boost(temp_knowledge_base):
    """Test that title matches get boosted"""
    retriever = KnowledgeRetriever(kb_path=temp_knowledge_base, use_embeddings=False)
    
    article = retriever.articles[0]  # Password Reset Guide
    email_text = "password reset guide help"
    
    score_with_title = retriever._keyword_score(email_text, article)
    
    # Test with content that doesn't match title
    email_text_no_title = "help with my account login"
    score_without_title = retriever._keyword_score(email_text_no_title, article)
    
    # Title match should get higher score
    assert score_with_title >= score_without_title

if __name__ == "__main__":
    pytest.main([__file__])