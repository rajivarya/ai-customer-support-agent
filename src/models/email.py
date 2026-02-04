"""
Email data models using Pydantic for validation.
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from .enums import Urgency, Topic, EscalationDecision, FollowUpAction

class IncomingEmail(BaseModel):
    """Raw incoming email"""
    email_id: str = Field(default_factory=lambda: f"email_{datetime.now().timestamp()}")
    subject: str
    body: str
    sender: str
    received_at: datetime = Field(default_factory=datetime.now)

class ProcessedEmail(BaseModel):
    """Fully processed email with all analysis"""
    email_id: str
    original_email: IncomingEmail
    
    # Classification results
    urgency: Urgency
    topic: Topic
    urgency_confidence: float = Field(ge=0.0, le=1.0)
    topic_confidence: float = Field(ge=0.0, le=1.0)
    
    # Knowledge retrieval
    retrieved_knowledge: List[str] = Field(default_factory=list)
    knowledge_relevance_score: float = Field(ge=0.0, le=1.0, default=0.0)
    
    # Response generation
    response_draft: str
    response_tone: str  # e.g., "professional", "empathetic", "urgent"
    
    # Escalation decision
    decision: EscalationDecision
    escalation_reason: Optional[str] = None
    
    # Follow-up scheduling
    followup_action: FollowUpAction
    followup_scheduled_time: Optional[datetime] = None
    followup_notes: Optional[str] = None
    
    # Processing metadata
    processed_at: datetime = Field(default_factory=datetime.now)
    processing_time_ms: float