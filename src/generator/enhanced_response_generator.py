"""
Enhanced response generator with LLM-powered dynamic responses.
"""
from typing import Dict, List, Optional
from ..utils.llm_client import LLMClient
from ..models.enums import Topic, Urgency
import re

class EnhancedResponseGenerator:
    """Enhanced response generator with LLM-powered dynamic responses"""
    
    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client
        
        # Scenario-specific context prompts for LLM (instead of hardcoded templates)
        self.scenario_contexts = {
            'password_reset': {
                'context': "The user needs help resetting their password. Provide step-by-step instructions for password reset and offer escalation if they don't receive the reset email.",
                'urgency': 'medium'
            },
            'export_crash': {
                'context': "The user is experiencing technical issues with export functionality. The export feature is crashing or failing. Provide troubleshooting steps and alternative solutions. Detect the specific export format mentioned.",
                'urgency': 'high'
            },
            'double_charge': {
                'context': "The user has been charged twice for the same subscription/service. This is urgent billing issue requiring immediate investigation and refund processing.",
                'urgency': 'high'
            },
            'transaction_reversal': {
                'context': "The user wants to reverse a transaction. This requires billing team intervention. Ask for transaction details and explain the reversal process.",
                'urgency': 'high'
            },
            'card_payment_failed': {
                'context': "The user's card transaction failed or was declined. This is a payment processing issue. Provide common reasons for card failures and request necessary details for investigation.",
                'urgency': 'high'
            },
            'dark_mode_request': {
                'context': "The user is requesting dark mode feature for mobile app. This is a feature request that should be acknowledged and passed to product team.",
                'urgency': 'low'
            },
            'api_integration': {
                'context': "The user is experiencing API integration issues with 504 errors. This is a technical problem requiring engineering team intervention.",
                'urgency': 'high'
            }
        }
        
        # General topic contexts for LLM
        self.topic_contexts = {
            Topic.ACCOUNT: {
                'context': "The user has an account-related issue. Provide helpful guidance for account management, login problems, or profile issues.",
                'urgency': 'medium'
            },
            Topic.TECHNICAL_ISSUE: {
                'context': "The user is experiencing a technical problem. Provide troubleshooting guidance and request specific error details.",
                'urgency': 'medium'
            },
            Topic.BILLING: {
                'context': "The user has a billing or payment concern. Provide assistance for payment issues, charges, refunds, or account billing questions.",
                'urgency': 'high'
            },
            Topic.FEATURE_REQUEST: {
                'context': "The user is suggesting a feature or improvement. Acknowledge their feedback and explain how it will be shared with the product team.",
                'urgency': 'low'
            },
            Topic.BUG: {
                'context': "The user is reporting a bug or system issue. Acknowledge the problem and explain the escalation process to the technical team.",
                'urgency': 'medium'
            }
        }
    
    def generate_response(
        self, 
        subject: str, 
        body: str, 
        topic: Topic, 
        urgency: Urgency, 
        tone: str = "professional",
        scenario_type: str = "general"
    ) -> str:
        """Generate LLM-powered dynamic response"""
        
        # Use LLM for all responses instead of hardcoded templates
        return self._generate_llm_response(subject, body, topic, urgency, tone, scenario_type)
    
    def _generate_llm_response(
        self, 
        subject: str, 
        body: str, 
        topic: Topic, 
        urgency: Urgency, 
        tone: str,
        scenario_type: str = "general"
    ) -> str:
        """LLM-powered response generation with context awareness"""
        
        # Get context based on scenario type or topic
        if scenario_type in self.scenario_contexts:
            context = self.scenario_contexts[scenario_type]['context']
        elif topic in self.topic_contexts:
            context = self.topic_contexts[topic]['context']
        else:
            context = "Provide helpful customer support assistance for the user's inquiry."
        
        # Build comprehensive system prompt
        system_prompt = f"""You are a professional customer support agent for an AI-powered customer support system.

Your task: Generate a {tone} response for a {topic.value} inquiry with {urgency.value} urgency.

Context: {context}

Customer's message:
Subject: {subject}
Body: {body}

Response Guidelines:
1. Be helpful and empathetic while maintaining professionalism
2. Address the specific issue mentioned by the customer
3. Provide actionable next steps or solutions
4. If escalation is needed, explain the process clearly
5. Keep the response concise but comprehensive
6. Use appropriate technical terminology based on the context
7. For payment/billing issues, be extra careful and professional
8. For technical issues, provide troubleshooting guidance
9. For account issues, provide clear step-by-step instructions
10. For feature requests, acknowledge and explain the feedback process

Generate a natural, conversational response that directly addresses the customer's concern."""
        
        try:
            response = self.llm_client.generate(
                prompt=f"Generate a customer support response for this {topic.value} inquiry: {subject} - {body}",
                system_prompt=system_prompt,
                temperature=0.7,
                max_tokens=500
            )
            
            # Debug: Print the LLM response
            print(f"LLM Response for {scenario_type}: {response}")
            
            # Clean up the response if needed
            if response and len(response.strip()) > 0:
                return response.strip()
            else:
                return self._get_fallback_response(subject, body, topic, tone)
                
        except Exception as e:
            # Debug: Print the error
            print(f"LLM Error for {scenario_type}: {str(e)}")
            # Fallback to basic response if LLM fails
            return self._get_fallback_response(subject, body, topic, tone)
    
    def _get_fallback_response(self, subject: str, body: str, topic: Topic, tone: str) -> str:
        """Fallback response if LLM generation fails"""
        fallback_responses = {
            Topic.ACCOUNT: "I'll help you with your account issue. Please provide more details about what you're experiencing, and I'll assist you accordingly.",
            Topic.TECHNICAL_ISSUE: "I'll assist you with this technical issue. Please provide specific details about the problem, including any error messages you're seeing.",
            Topic.BILLING: "I'll address your billing concern right away. Please provide details about the payment or transaction issue, and I'll ensure it gets proper attention.",
            Topic.FEATURE_REQUEST: "Thank you for your feedback. I'll pass your suggestion along to our product team for consideration.",
            Topic.BUG: "I'll help you with this bug report. Please provide details about the issue you're experiencing, and I'll escalate it to our technical team."
        }
        
        return fallback_responses.get(topic, "I understand your concern and I'm here to help. Let me connect you with the right team to address this issue properly.")
    
    def get_escalation_note(self, scenario_type: str, subject: str = "", body: str = "") -> str:
        """Get escalation note for scenario"""
        escalation_notes = {
            'password_reset': 'User needs password reset assistance',
            'export_crash': f'Critical bug: Export feature crashes with {self._detect_export_format(subject, body)} format',
            'double_charge': 'URGENT: Customer charged twice for subscription',
            'transaction_reversal': 'URGENT: Customer requests transaction reversal',
            'card_payment_failed': 'URGENT: Card transaction failed - payment processing issue',
            'dark_mode_request': 'Feature request: Add dark mode to mobile app',
            'api_integration': 'URGENT: API integration failing with 504 errors'
        }
        
        if scenario_type in escalation_notes:
            note = escalation_notes[scenario_type]
            # Handle export format detection
            if scenario_type == 'export_crash':
                format_detected = self._detect_export_format(subject, body)
                note = note.replace('{format}', format_detected)
            return note
        
        return f"Customer inquiry about {scenario_type}"
    
    def _detect_export_format(self, subject: str, body: str) -> str:
        """Detect the specific export format mentioned by the user"""
        text = f"{subject} {body}".lower()
        
        # Check for specific format mentions
        format_patterns = {
            'pdf': ['pdf'],
            'excel': ['excel', 'xlsx', 'xls'],
            'csv': ['csv'],
            'word': ['word', 'docx', 'doc'],
            'powerpoint': ['powerpoint', 'pptx', 'ppt'],
            'json': ['json'],
            'xml': ['xml']
        }
        
        for format_name, keywords in format_patterns.items():
            for keyword in keywords:
                if keyword in text:
                    return format_name.upper()
        
        # Default if no specific format detected
        return 'SPECIFIED'