"""
Enhanced escalation engine with scenario-specific rules.
"""
from typing import Dict, List, Optional, Tuple
from ..models.enums import Topic, Urgency, EscalationDecision, FollowUpAction
from ..models.email import IncomingEmail
from datetime import datetime, timedelta
import re

class EnhancedEscalationEngine:
    """Enhanced escalation engine with scenario-specific handling"""
    
    def __init__(self):
        # Scenario-specific escalation rules
        self.scenario_rules = {
            'password_reset': {
                'decision': EscalationDecision.AUTO_REPLY,
                'reason': 'Standard password reset can be handled automatically',
                'followup': FollowUpAction.WAIT_CUSTOMER_CONFIRMATION,
                'duration_hours': 24
            },
            'export_crash': {
                'decision': EscalationDecision.ESCALATE_TO_HUMAN,
                'reason': 'Technical bug requiring engineering investigation',
                'followup': FollowUpAction.WAIT_ENGINEERING_FIX,
                'duration_hours': 72
            },
            'double_charge': {
                'decision': EscalationDecision.ESCALATE_TO_HUMAN,
                'reason': 'Billing dispute requiring immediate human review',
                'followup': FollowUpAction.WAIT_BILLING_REVIEW,
                'duration_hours': 48
            },
            'dark_mode_request': {
                'decision': EscalationDecision.AUTO_REPLY,
                'reason': 'Feature request can be acknowledged and tracked',
                'followup': FollowUpAction.NONE,
                'duration_hours': 168  # 1 week
            },
            'api_integration': {
                'decision': EscalationDecision.ESCALATE_TO_HUMAN,
                'reason': 'API integration issues require technical team intervention',
                'followup': FollowUpAction.WAIT_ENGINEERING_FIX,
                'duration_hours': 24
            }
        }
        
        # General escalation rules for non-scenario cases
        self.general_rules = {
            # High urgency always escalates
            (Urgency.HIGH, Topic.BILLING): (EscalationDecision.ESCALATE_TO_HUMAN, "High urgency billing issues require human review"),
            (Urgency.HIGH, Topic.TECHNICAL_ISSUE): (EscalationDecision.ESCALATE_TO_HUMAN, "High urgency technical issues need immediate attention"),
            
            # Medium urgency depends on topic
            (Urgency.MEDIUM, Topic.BILLING): (EscalationDecision.ESCALATE_TO_HUMAN, "Billing issues require human review"),
            (Urgency.MEDIUM, Topic.TECHNICAL_ISSUE): (EscalationDecision.AUTO_REPLY, "Medium technical issues can be handled with standard responses"),
            (Urgency.MEDIUM, Topic.ACCOUNT): (EscalationDecision.AUTO_REPLY, "Account issues can be handled automatically"),
            
            # Low urgency generally auto-replies
            (Urgency.LOW, Topic.FEATURE_REQUEST): (EscalationDecision.AUTO_REPLY, "Feature requests can be acknowledged and tracked"),
            (Urgency.LOW, Topic.BUG): (EscalationDecision.AUTO_REPLY, "Bug reports can be acknowledged and tracked")
        }
        
        # Follow-up action mappings
        self.followup_mappings = {
            EscalationDecision.ESCALATE_TO_HUMAN: {
                Topic.BILLING: FollowUpAction.WAIT_BILLING_REVIEW,
                Topic.TECHNICAL_ISSUE: FollowUpAction.WAIT_ENGINEERING_FIX,
                Topic.ACCOUNT: FollowUpAction.WAIT_CUSTOMER_CONFIRMATION,
                Topic.FEATURE_REQUEST: FollowUpAction.NONE,
                Topic.BUG: FollowUpAction.WAIT_ENGINEERING_FIX
            },
            EscalationDecision.AUTO_REPLY: {
                Topic.ACCOUNT: FollowUpAction.WAIT_CUSTOMER_CONFIRMATION,
                Topic.FEATURE_REQUEST: FollowUpAction.NONE,
                Topic.BUG: FollowUpAction.NONE,
                Topic.TECHNICAL_ISSUE: FollowUpAction.WAIT_CUSTOMER_CONFIRMATION
            }
        }
    
    def make_decision(
        self, 
        email: IncomingEmail,
        scenario_type: str = "general",
        topic_confidence: float = 0.5,
        urgency_confidence: float = 0.5,
        topic: Topic = Topic.BUG,
        urgency: Urgency = Urgency.MEDIUM,
        confidence_threshold: float = 0.7
    ) -> Tuple[EscalationDecision, str, FollowUpAction, datetime]:
        """Make escalation decision with scenario-specific handling"""
        
        # Use scenario-specific rules if available
        if scenario_type in self.scenario_rules:
            rule = self.scenario_rules[scenario_type]
            scheduled_time = datetime.now() + timedelta(hours=rule['duration_hours'])
            return rule['decision'], rule['reason'], rule['followup'], scheduled_time
        
        # Check confidence threshold
        if urgency_confidence < confidence_threshold or topic_confidence < confidence_threshold:
            scheduled_time = datetime.now() + timedelta(hours=24)
            return EscalationDecision.ESCALATE_TO_HUMAN, "Low confidence classification requires human review", FollowUpAction.WAIT_CUSTOMER_CONFIRMATION, scheduled_time
        
        # Use general rules
        key = (urgency, topic)
        if key in self.general_rules:
            decision, reason = self.general_rules[key]
        else:
            # Default logic
            if urgency == Urgency.HIGH:
                decision = EscalationDecision.ESCALATE_TO_HUMAN
                reason = "High urgency issues require human attention"
            else:
                decision = EscalationDecision.AUTO_REPLY
                reason = "Standard response appropriate for this inquiry"
        
        # Determine follow-up action
        followup = self._get_followup_action(decision, topic)
        duration = self._get_followup_duration(decision, topic)
        scheduled_time = datetime.now() + timedelta(hours=duration)
        
        return decision, reason, followup, scheduled_time
    
    def _get_followup_action(self, decision: EscalationDecision, topic: Topic) -> FollowUpAction:
        """Get appropriate follow-up action"""
        if decision in self.followup_mappings:
            if topic in self.followup_mappings[decision]:
                return self.followup_mappings[decision][topic]
        
        # Default mappings
        if decision == EscalationDecision.ESCALATE_TO_HUMAN:
            return FollowUpAction.WAIT_CUSTOMER_CONFIRMATION
        else:
            return FollowUpAction.WAIT_CUSTOMER_CONFIRMATION
    
    def _get_followup_duration(self, decision: EscalationDecision, topic: Topic) -> int:
        """Get follow-up duration in hours"""
        if decision == EscalationDecision.ESCALATE_TO_HUMAN:
            if topic == Topic.BILLING:
                return 48  # 2 days for billing
            elif topic == Topic.TECHNICAL_ISSUE:
                return 72  # 3 days for technical
            else:
                return 24  # 1 day for others
        else:
            if topic == Topic.FEATURE_REQUEST:
                return 168  # 1 week for feature requests
            else:
                return 24  # 1 day for standard responses
    
    def get_escalation_priority(self, scenario_type: str, urgency: Urgency) -> int:
        """Get escalation priority (1=highest, 5=lowest)"""
        if scenario_type in self.scenario_rules:
            rule = self.scenario_rules[scenario_type]
            if rule['decision'] == EscalationDecision.ESCALATE_TO_HUMAN:
                if urgency == Urgency.HIGH:
                    return 1  # Highest priority
                else:
                    return 2  # High priority
        
        # General priority mapping
        if urgency == Urgency.HIGH:
            return 2
        elif urgency == Urgency.MEDIUM:
            return 3
        else:
            return 4