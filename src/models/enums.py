"""
Enumerations for classification categories and decisions.
"""
from enum import Enum

class Urgency(str, Enum):
    """Email urgency levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

class Topic(str, Enum):
    """Email topic categories"""
    ACCOUNT = "account"
    BILLING = "billing"
    BUG = "bug"
    FEATURE_REQUEST = "feature_request"
    TECHNICAL_ISSUE = "technical_issue"

class EscalationDecision(str, Enum):
    """Escalation decision types"""
    AUTO_REPLY = "auto_reply"
    ESCALATE_TO_HUMAN = "escalate_to_human"

class FollowUpAction(str, Enum):
    """Follow-up action types"""
    NONE = "none"
    WAIT_CUSTOMER_CONFIRMATION = "wait_customer_confirmation"
    WAIT_ENGINEERING_FIX = "wait_engineering_fix"
    WAIT_BILLING_REVIEW = "wait_billing_review"