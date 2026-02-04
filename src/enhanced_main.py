"""
Enhanced main orchestrator with scenario-specific processing.
"""
import time
import uuid
import os
from datetime import datetime, timedelta
from typing import Optional

from .models.email import IncomingEmail, ProcessedEmail
from .models.enums import Topic, Urgency, EscalationDecision, FollowUpAction
from .utils.llm_client import LLMClient
from .utils.logger import setup_logger
from .classifier.enhanced_topic_classifier import TopicClassifier
from .classifier.enhanced_urgency_classifier import EnhancedUrgencyClassifier
from .retriever.knowledge_retriever import KnowledgeRetriever
from .generator.enhanced_response_generator import EnhancedResponseGenerator
from .escalation.enhanced_escalation_engine import EnhancedEscalationEngine

class EnhancedCustomerSupportAgent:
    """Enhanced customer support agent with scenario-specific processing"""
    
    def __init__(
        self,
        llm_provider: Optional[str] = None,
        llm_model: Optional[str] = None,
        api_key: Optional[str] = None
    ):
        """Initialize enhanced customer support agent"""
        self.logger = setup_logger("enhanced_ai_support_agent")
        
        # Set defaults from environment if not provided
        if not llm_provider:
            llm_provider = os.environ.get('LLM_PROVIDER', 'gemini')
        if not llm_model:
            llm_model = os.environ.get('LLM_MODEL', 'gemini-2.0-flash')
        if not api_key:
            api_key = os.environ.get('GEMINI_API_KEY') or os.environ.get('GOOGLE_API_KEY')
        
        self.logger.info(f"Initializing Enhanced Customer Support Agent with {llm_provider}")
        
        # Initialize LLM client
        self.llm_client = LLMClient(
            provider=llm_provider,
            model=llm_model,
            api_key=api_key
        )
        self.llm_provider = self.llm_client.provider
        self.llm_model = self.llm_client.model
        
        # Initialize enhanced components
        self.topic_classifier = TopicClassifier(self.llm_client)
        self.urgency_classifier = EnhancedUrgencyClassifier(self.llm_client)
        self.knowledge_retriever = KnowledgeRetriever()
        self.response_generator = EnhancedResponseGenerator(self.llm_client)
        self.escalation_engine = EnhancedEscalationEngine()
        
        self.logger.info("All enhanced components initialized successfully")
    
    def process_email(self, incoming_email: IncomingEmail) -> ProcessedEmail:
        """Process email with enhanced scenario detection"""
        start_time = time.time()
        email_id = f"email_{uuid.uuid4().hex[:8]}.{int(time.time())}"
        
        self.logger.info(f"Processing email {email_id}: {incoming_email.subject}")
        
        try:
            # Step 1: Identify scenario type
            scenario_type = self.topic_classifier.get_scenario_type(
                incoming_email.subject, 
                incoming_email.body
            )
            self.logger.info(f"  Scenario identified: {scenario_type}")
            
            # Step 2: Classify topic with scenario awareness
            topic, topic_confidence = self.topic_classifier.classify_topic(
                incoming_email.subject, 
                incoming_email.body
            )
            self.logger.info(f"  Topic: {topic.value} (confidence: {topic_confidence:.2f})")
            
            # Step 3: Classify urgency with scenario awareness
            urgency, urgency_confidence = self.urgency_classifier.classify_urgency(
                incoming_email.subject, 
                incoming_email.body,
                scenario_type
            )
            self.logger.info(f"  Urgency: {urgency.value} (confidence: {urgency_confidence:.2f})")
            
            # Step 4: Retrieve relevant knowledge
            retrieved_knowledge, relevance_score = self.knowledge_retriever.retrieve(
                incoming_email.subject + " " + incoming_email.body,
                topic,
                top_k=3
            )
            self.logger.info(f"  Retrieved {len(retrieved_knowledge)} articles (relevance: {relevance_score:.2f})")
            
            # Step 5: Generate scenario-specific response
            response_draft, response_tone = self._generate_scenario_response(
                incoming_email,
                topic,
                urgency,
                scenario_type
            )
            self.logger.info(f"  Generated response with {response_tone} tone")
            
            # Step 6: Make escalation decision - pass classification results instead of IncomingEmail
            decision, escalation_reason, followup_action, followup_time = self.escalation_engine.make_decision(
                incoming_email,  # Pass the original email
                scenario_type,
                topic_confidence,
                urgency_confidence,
                topic,
                urgency
            )
            self.logger.info(f"  Decision: {decision.value}")
            self.logger.info(f"  Reason: {escalation_reason}")
            self.logger.info(f"  Follow-up: {followup_action.value}")
            
            # Step 7: Schedule follow-up
            followup_notes = self.response_generator.get_escalation_note(
                scenario_type, 
                incoming_email.subject, 
                incoming_email.body
            )
            
            # Calculate processing time
            processing_time_ms = (time.time() - start_time) * 1000
            
            # Create processed email
            processed_email = ProcessedEmail(
                email_id=email_id,
                original_email=incoming_email,
                topic=topic,
                topic_confidence=topic_confidence,
                urgency=urgency,
                urgency_confidence=urgency_confidence,
                retrieved_knowledge=retrieved_knowledge,
                knowledge_relevance_score=relevance_score,
                response_draft=response_draft,
                response_tone=response_tone,
                decision=decision,
                escalation_reason=escalation_reason,
                followup_action=followup_action,
                followup_scheduled_time=followup_time,
                followup_notes=followup_notes,
                processed_at=datetime.now(),
                processing_time_ms=processing_time_ms
            )
            
            self.logger.info(f"Email {email_id} processed in {processing_time_ms:.2f}ms")
            return processed_email
            
        except Exception as e:
            self.logger.error(f"Error processing email {email_id}: {str(e)}")
            processing_time_ms = (time.time() - start_time) * 1000
            
            # Return fallback processed email
            return ProcessedEmail(
                email_id=email_id,
                original_email=incoming_email,
                topic=Topic.BUG,
                topic_confidence=0.5,
                urgency=Urgency.MEDIUM,
                urgency_confidence=0.5,
                retrieved_knowledge=[],
                knowledge_relevance_score=0.0,
                response_draft="I apologize, but I encountered an error processing your request. A human agent will review your inquiry shortly.",
                response_tone="professional",
                decision=EscalationDecision.ESCALATE_TO_HUMAN,
                escalation_reason="Processing error - requires human review",
                followup_action=FollowUpAction.WAIT_CUSTOMER_CONFIRMATION,
                followup_scheduled_time=datetime.now() + timedelta(hours=24),
                followup_notes="Processing error occurred",
                processed_at=datetime.now(),
                processing_time_ms=processing_time_ms
            )
    
    def _generate_scenario_response(
        self, 
        email: IncomingEmail, 
        topic: Topic, 
        urgency: Urgency, 
        scenario_type: str
    ) -> tuple[str, str]:
        """Generate scenario-specific response"""
        # Determine appropriate tone based on urgency and scenario
        tone = self._determine_response_tone(urgency, scenario_type)
        
        # Generate response using enhanced generator
        response = self.response_generator.generate_response(
            email.subject,
            email.body,
            topic,
            urgency,
            tone,
            scenario_type
        )
        
        return response, tone
    
    def _determine_response_tone(self, urgency: Urgency, scenario_type: str) -> str:
        """Determine appropriate response tone"""
        if urgency == Urgency.HIGH:
            if scenario_type in ['double_charge', 'api_integration']:
                return 'empathetic'
            else:
                return 'professional'
        elif urgency == Urgency.LOW:
            if scenario_type == 'dark_mode_request':
                return 'friendly'
            else:
                return 'professional'
        else:
            if scenario_type == 'password_reset':
                return 'friendly'
            else:
                return 'professional'
    
    def get_scenario_statistics(self) -> dict:
        """Get scenario processing statistics"""
        return {
            "supported_scenarios": list(self.topic_classifier.scenario_patterns.keys()),
            "scenario_urgency_mapping": self.urgency_classifier.scenario_urgency,
            "escalation_rules": {k: v['decision'].value for k, v in self.escalation_engine.scenario_rules.items()}
        }