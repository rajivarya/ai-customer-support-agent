"""
Configuration management settings.
"""
import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Settings:
    """Application configuration settings"""
    
    # LLM Configuration
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "anthropic")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "claude-sonnet-4-20250514")
    OPENAI_API_KEY: Optional[str] = os.getenv("OPENAI_API_KEY")
    ANTHROPIC_API_KEY: Optional[str] = os.getenv("ANTHROPIC_API_KEY")
    GEMINI_API_KEY: Optional[str] = os.getenv("GEMINI_API_KEY")
    
    # Application Settings
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    ENABLE_EMBEDDINGS: bool = os.getenv("ENABLE_EMBEDDINGS", "false").lower() == "true"
    
    # Knowledge Base Settings
    KNOWLEDGE_BASE_PATH: str = "config/knowledge_base.json"
    MAX_KB_ARTICLES: int = 3
    
    # Classification Settings
    CONFIDENCE_THRESHOLD: float = 0.7
    ESCALATION_THRESHOLD: float = 0.5
    
    # Response Settings
    MAX_RESPONSE_LENGTH: int = 1000
    RESPONSE_TEMPERATURE: float = 0.7
    
    @classmethod
    def validate(cls) -> bool:
        """Validate required settings"""
        if cls.LLM_PROVIDER == "anthropic" and not cls.ANTHROPIC_API_KEY:
            raise ValueError("ANTHROPIC_API_KEY is required when using Anthropic provider")
        if cls.LLM_PROVIDER == "openai" and not cls.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is required when using OpenAI provider")
        if cls.LLM_PROVIDER == "gemini" and not cls.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY is required when using Gemini provider")
        return True