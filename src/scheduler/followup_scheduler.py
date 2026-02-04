"""
Follow-up action scheduling logic.
"""
from typing import Tuple, Optional
from datetime import datetime, timedelta
from ..models.enums import FollowUpAction, EscalationDecision, Topic

class FollowUpScheduler:
    """Schedules follow-up actions based on decision and topic"""
    
    def __init__(self):
        # Action phrases that indicate customer needs to do something
        self.customer_action_phrases = [
            "please provide", "can you confirm", "let us know",
            "send us", "could you share", "we need", "please try",
            "please check", "could you verify", "please update",
            "we require", "please send", "can you test"
        ]
    
    def schedule(
        self,
        decision: EscalationDecision,
        topic: Topic,
        response_draft: str
    ) -> Tuple[FollowUpAction, Optional[datetime], str]:
        """
        Determine if follow-up is needed and when.
        
        Follow-up logic:
        1. AUTO_REPLY + waiting for customer action → WAIT_CUSTOMER_CONFIRMATION (3 days)
        2. ESCALATE + BUG → WAIT_ENGINEERING_FIX (5 days)
        3. ESCALATE + BILLING → WAIT_BILLING_REVIEW (2 days)
        4. ESCALATE + TECHNICAL_ISSUE → WAIT_ENGINEERING_FIX (5 days)
        5. Otherwise → NONE
        
        Args:
            decision: Escalation decision
            topic: Email topic
            response_draft: Generated response text
            
        Returns:
            Tuple of (FollowUpAction, scheduled_time, notes)
        """
        # Check if response asks customer to take action
        if decision == EscalationDecision.AUTO_REPLY:
            if self._response_requests_customer_action(response_draft):
                scheduled_time = datetime.now() + timedelta(days=3)
                return (
                    FollowUpAction.WAIT_CUSTOMER_CONFIRMATION,
                    scheduled_time,
                    "Follow up if customer hasn't responded with requested information"
                )
        
        # Escalated cases need follow-up tracking
        if decision == EscalationDecision.ESCALATE_TO_HUMAN:
            if topic == Topic.BUG:
                scheduled_time = datetime.now() + timedelta(days=5)
                return (
                    FollowUpAction.WAIT_ENGINEERING_FIX,
                    scheduled_time,
                    "Check on bug fix status with engineering team"
                )
            elif topic == Topic.BILLING:
                scheduled_time = datetime.now() + timedelta(days=2)
                return (
                    FollowUpAction.WAIT_BILLING_REVIEW,
                    scheduled_time,
                    "Follow up on billing investigation"
                )
            elif topic == Topic.TECHNICAL_ISSUE:
                scheduled_time = datetime.now() + timedelta(days=5)
                return (
                    FollowUpAction.WAIT_ENGINEERING_FIX,
                    scheduled_time,
                    "Monitor technical issue resolution"
                )
            elif topic == Topic.ACCOUNT:
                # Account issues might need follow-up if complex
                if self._is_complex_account_issue(response_draft):
                    scheduled_time = datetime.now() + timedelta(days=3)
                    return (
                        FollowUpAction.WAIT_CUSTOMER_CONFIRMATION,
                        scheduled_time,
                        "Follow up on account resolution if customer confirms issue persists"
                    )
        
        # Feature requests don't typically need immediate follow-up
        if topic == Topic.FEATURE_REQUEST:
            return FollowUpAction.NONE, None, "Feature request logged, no immediate follow-up needed"
        
        return FollowUpAction.NONE, None, "No follow-up required"
    
    def _response_requests_customer_action(self, response: str) -> bool:
        """Check if response asks customer to provide information or take action"""
        response_lower = response.lower()
        return any(phrase in response_lower for phrase in self.customer_action_phrases)
    
    def _is_complex_account_issue(self, response: str) -> bool:
        """Check if account issue appears complex enough to warrant follow-up"""
        complex_indicators = [
            "security", "verification", "identity", "documentation",
            "manual review", "special case", "exception", "investigation"
        ]
        response_lower = response.lower()
        return any(indicator in response_lower for indicator in complex_indicators)
    
    def get_follow_up_priority(self, action: FollowUpAction) -> str:
        """Get priority level for follow-up actions"""
        priority_map = {
            FollowUpAction.WAIT_BILLING_REVIEW: "HIGH",
            FollowUpAction.WAIT_ENGINEERING_FIX: "MEDIUM",
            FollowUpAction.WAIT_CUSTOMER_CONFIRMATION: "LOW",
            FollowUpAction.NONE: "NONE"
        }
        return priority_map.get(action, "LOW")
    
    def calculate_follow_up_deadline(self, action: FollowUpAction, base_time: datetime) -> datetime:
        """Calculate follow-up deadline based on action type"""
        deadline_map = {
            FollowUpAction.WAIT_BILLING_REVIEW: timedelta(days=2),
            FollowUpAction.WAIT_ENGINEERING_FIX: timedelta(days=5),
            FollowUpAction.WAIT_CUSTOMER_CONFIRMATION: timedelta(days=3),
            FollowUpAction.NONE: timedelta(days=0)
        }
        return base_time + deadline_map.get(action, timedelta(days=0))
    
    def format_follow_up_summary(self, action: FollowUpAction, scheduled_time: Optional[datetime], 
                               notes: Optional[str]) -> str:
        """Format follow-up information for display"""
        if action == FollowUpAction.NONE:
            return "No follow-up required"
        
        time_str = scheduled_time.strftime("%Y-%m-%d %H:%M") if scheduled_time else "Not scheduled"
        priority = self.get_follow_up_priority(action)
        
        summary = f"Follow-up: {action.value.replace('_', ' ').title()}\n"
        summary += f"Priority: {priority}\n"
        summary += f"Scheduled: {time_str}\n"
        if notes:
            summary += f"Notes: {notes}"
        
        return summary