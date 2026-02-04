# AI-Powered Customer Support Agent

A production-ready AI system that processes customer emails end-to-end with intelligent classification, response generation, escalation, and follow-up scheduling.

## 🎯 Overview

This system demonstrates a complete customer support automation pipeline that:
- **Classifies** customer emails by urgency and topic using hybrid rule-based + LLM approaches
- **Retrieves** relevant knowledge base articles using keyword matching or semantic search
- **Generates** professional, empathetic responses adapted to urgency level
- **Decides** whether to auto-reply or escalate to human agents using clear rule hierarchies
- **Schedules** appropriate follow-up actions based on decision and topic

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Incoming      │    │   Preprocessor  │    │  Classifiers    │
│    Email        │───▶│   (Clean &      │───▶│ (Urgency &      │
│                 │    │    Normalize)   │    │   Topic)        │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                                        │
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Follow-up     │    │   Escalation    │    │   Knowledge     │
│   Scheduler     │◀───│   Engine        │◀───│   Retriever     │
│                 │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                                        │
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Processed     │    │   Response      │    │   Response      │
│    Email        │◀───│   Generator     │◀───│   Draft         │
│                 │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 📁 Project Structure

```
ai-customer-support-agent/
├── README.md                          # This file
├── requirements.txt                   # Python dependencies
├── .env.example                       # Environment variables template
├── config/
│   ├── __init__.py
│   ├── settings.py                    # Configuration management
│   └── knowledge_base.json            # Mock knowledge base data
├── src/
│   ├── __init__.py
│   ├── main.py                        # Main entry point & orchestrator
│   ├── models/
│   │   ├── __init__.py
│   │   ├── email.py                   # Email data models
│   │   └── enums.py                   # Urgency, Topic, Decision enums
│   ├── preprocessor/
│   │   ├── __init__.py
│   │   └── email_preprocessor.py      # Text sanitization & normalization
│   ├── classifier/
│   │   ├── __init__.py
│   │   ├── urgency_classifier.py      # Urgency classification logic
│   │   └── topic_classifier.py        # Topic classification logic
│   ├── retriever/
│   │   ├── __init__.py
│   │   ├── knowledge_retriever.py     # Knowledge base search
│   │   └── embeddings.py              # Semantic similarity utilities
│   ├── generator/
│   │   ├── __init__.py
│   │   └── response_generator.py      # LLM-based response generation
│   ├── escalation/
│   │   ├── __init__.py
│   │   └── escalation_engine.py       # Auto-reply vs escalation logic
│   ├── scheduler/
│   │   ├── __init__.py
│   │   └── followup_scheduler.py      # Follow-up scheduling logic
│   └── utils/
│       ├── __init__.py
│       ├── llm_client.py              # LLM API wrapper (OpenAI/Anthropic)
│       └── logger.py                  # Logging utilities
├── tests/
│   ├── __init__.py
│   ├── test_classifier.py
│   ├── test_retriever.py
│   ├── test_generator.py
│   └── test_escalation.py
├── examples/
│   ├── sample_emails.json             # 5+ sample emails covering all scenarios
│   └── run_examples.py                # Script to process sample emails
└── output/
    └── results/                       # Processed email outputs
```

## 🚀 Quick Start

### 1. Installation

```bash
# Clone the repository
git clone <repository-url>
cd ai-customer-support-agent

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your API keys
```

### 2. Configuration

Edit `.env` file with your API keys:

```bash
# Choose your LLM provider
LLM_PROVIDER=anthropic  # or "openai"
ANTHROPIC_API_KEY=your_anthropic_key_here
# OR
OPENAI_API_KEY=your_openai_key_here

# Optional settings
LLM_MODEL=claude-sonnet-4-20250514
ENABLE_EMBEDDINGS=false
LOG_LEVEL=INFO
```

### 3. Run Examples

```bash
# Process sample emails
python examples/run_examples.py

# Or process a single email
python src/main.py --subject "Help with password" --body "I forgot my password"
```

## 📊 Features

### 🎯 Classification System

**Urgency Classification:**
- **HIGH**: Immediate business impact, security issues, payment failures
- **MEDIUM**: Account issues, bugs affecting work, billing questions  
- **LOW**: General questions, feature requests, minor issues

**Topic Classification:**
- **ACCOUNT**: Login, password, authentication, access issues
- **BILLING**: Payments, charges, subscriptions, refunds
- **BUG**: Software defects, crashes, errors
- **FEATURE_REQUEST**: Suggestions, enhancements, new features
- **TECHNICAL_ISSUE**: API problems, integration issues, performance

### 🧠 Knowledge Retrieval

- **Keyword-based search**: Fast, deterministic matching
- **Semantic search**: Optional embedding-based similarity (requires `sentence-transformers`)
- **Topic filtering**: Articles filtered by classified topic
- **Relevance scoring**: Ranked by relevance to customer query

### 📝 Response Generation

- **Tone adaptation**: Responses adapt to urgency level
- **Knowledge integration**: Uses retrieved KB articles for accuracy
- **Hallucination prevention**: Only uses provided knowledge base
- **Professional formatting**: Clean, customer-ready responses

### ⚖️ Escalation Logic

Clear decision hierarchy:
1. **Always escalate**: High-urgency billing issues
2. **Escalate**: Low classification confidence (< 0.5)
3. **Escalate**: No relevant knowledge found (< 0.5)
4. **Escalate**: High urgency issues
5. **Escalate**: Complex technical issues
6. **Auto-reply**: Low urgency with high confidence (> 0.8)
7. **Default**: Escalate (safety-first)

### 📅 Follow-up Scheduling

- **Customer confirmation** (3 days): When response asks for customer action
- **Engineering fix** (5 days): Bugs and technical issues
- **Billing review** (2 days): Billing investigations
- **None**: Feature requests and resolved issues

## 🧪 Testing

```bash
# Run all tests
pytest tests/

# Run specific test file
pytest tests/test_classifier.py

# Run with coverage
pytest --cov=src tests/
```

### Test Coverage

- **Classification tests**: Urgency and topic classification logic
- **Retrieval tests**: Knowledge base search and scoring
- **Generator tests**: Response generation and tone adaptation
- **Escalation tests**: Decision logic and rule hierarchy

## 📈 Usage Examples

### Command Line Interface

```bash
# Process email from file
python src/main.py --email-file examples/sample_emails.json

# Process email directly
python src/main.py \
  --subject "URGENT: Can't access account" \
  --body "I'm locked out and need immediate help" \
  --sender "customer@example.com"

# Use OpenAI instead of Anthropic
python src/main.py --provider openai --subject "Help needed" --body "My question"

# Enable semantic search
python src/main.py --embeddings --subject "API help" --body "Integration issues"
```

### Python API

```python
from src.main import CustomerSupportAgent
from src.models.email import IncomingEmail

# Initialize agent
agent = CustomerSupportAgent(llm_provider="anthropic")

# Create email
email = IncomingEmail(
    subject="Password reset help",
    body="I forgot my password and can't log in",
    sender="user@example.com"
)

# Process email
result = agent.process_email(email)

print(f"Urgency: {result.urgency.value}")
print(f"Topic: {result.topic.value}")
print(f"Decision: {result.decision.value}")
print(f"Response: {result.response_draft}")
```

## 🔧 Configuration

### Settings

All configuration is managed through `config/settings.py`:

```python
# LLM Configuration
LLM_PROVIDER = "anthropic"  # or "openai"
LLM_MODEL = "claude-sonnet-4-20250514"

# Application Settings
ENABLE_EMBEDDINGS = False
MAX_KB_ARTICLES = 3
CONFIDENCE_THRESHOLD = 0.7
ESCALATION_THRESHOLD = 0.5

# Response Settings
MAX_RESPONSE_LENGTH = 1000
RESPONSE_TEMPERATURE = 0.7
```

### Knowledge Base

Edit `config/knowledge_base.json` to add articles:

```json
{
  "articles": [
    {
      "id": "kb_001",
      "topic": "account",
      "title": "How to Reset Your Password",
      "content": "Step-by-step password reset instructions...",
      "keywords": ["password", "reset", "login"]
    }
  ]
}
```

## 📊 Sample Scenarios

The system handles 5 key scenarios:

1. **Account Issues** - Password reset, login problems
2. **Bug Reports** - Feature failures, crashes
3. **Billing Urgency** - Duplicate charges, payment issues
4. **Feature Requests** - Enhancement suggestions
5. **Technical Issues** - API problems, integration failures

Run `python examples/run_examples.py` to see all scenarios in action.

## 🛠️ Development

### Adding New Topics

1. Add topic to `src/models/enums.py`
2. Add keywords to `src/classifier/topic_classifier.py`
3. Add knowledge articles to `config/knowledge_base.json`
4. Update escalation rules in `src/escalation/escalation_engine.py`

### Custom Classification Rules

Modify keyword lists in classifiers:

```python
# In urgency_classifier.py
HIGH_URGENCY_KEYWORDS = [
    "urgent", "emergency", "critical",
    # Add your custom keywords
]
```

### Custom Escalation Logic

Update decision tree in `escalation_engine.py`:

```python
def decide(self, urgency, topic, ...):
    # Add your custom rules
    if custom_condition:
        return EscalationDecision.ESCALATE_TO_HUMAN, "Custom reason"
```

## 📝 Logging

The system provides comprehensive logging:

```python
# Logs are written to both console and files
# File location: logs/ai_support_agent.log
# Log levels: DEBUG, INFO, WARNING, ERROR
```

## 🔒 Security & Safety

- **API Key Security**: Keys loaded from environment variables only
- **Input Validation**: Pydantic models validate all inputs
- **Error Handling**: Graceful fallbacks for all failures
- **Safety-First**: Default to human escalation when uncertain
- **No Hallucinations**: Responses limited to knowledge base content

## 🚀 Production Deployment

### Environment Setup

```bash
# Production environment variables
export LLM_PROVIDER=anthropic
export ANTHROPIC_API_KEY=your_production_key
export LOG_LEVEL=WARNING
export ENABLE_EMBEDDINGS=true  # For better semantic search
```

### Docker Deployment

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["python", "src/main.py"]
```

### Monitoring

- Monitor processing times (target: < 2 seconds per email)
- Track escalation rates (target: < 30% auto-reply)
- Watch LLM API costs and rate limits
- Log classification confidence distributions

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Add tests for new functionality
4. Ensure all tests pass (`pytest`)
5. Commit changes (`git commit -m 'Add amazing feature'`)
6. Push to branch (`git push origin feature/amazing-feature`)
7. Open Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **Anthropic** - Claude models for intelligent classification and generation
- **OpenAI** - GPT models as alternative LLM provider
- **Sentence Transformers** - Semantic search capabilities
- **Pydantic** - Data validation and modeling
- **pytest** - Testing framework

## 📞 Support

For questions, issues, or contributions:
- Create an issue in the repository
- Review the test files for usage examples
- Check the logs for debugging information

---

**Built with ❤️ for intelligent customer support automation**