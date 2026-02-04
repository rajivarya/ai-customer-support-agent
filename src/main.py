"""
Main orchestrator: coordinates all components to process emails end-to-end.
"""
import time
import os
import sys
from typing import Optional
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.models.email import IncomingEmail, ProcessedEmail
from src.models.enums import *
from src.preprocessor.email_preprocessor import EmailPreprocessor
from src.classifier.urgency_classifier import UrgencyClassifier
from src.classifier.topic_classifier import TopicClassifier
from src.retriever.knowledge_retriever import KnowledgeRetriever
from src.generator.response_generator import ResponseGenerator
from src.escalation.escalation_engine import EscalationEngine
from src.scheduler.followup_scheduler import FollowUpScheduler
from src.utils.llm_client import LLMClient
from src.utils.logger import setup_logger
from config.settings import Settings

logger = setup_logger("ai_support_agent")


class CustomerSupportAgent:
    """Main orchestrator for email processing pipeline"""
    
    def __init__(
        self,
        llm_provider: Optional[str] = None,
        llm_model: Optional[str] = None,
        use_embeddings: Optional[bool] = None
    ):
        """
        Initialize the customer support agent.
        
        Args:
            llm_provider: LLM provider ("openai", "anthropic", or "gemini")
            llm_model: Specific model to use
            use_embeddings: Whether to use embeddings for knowledge retrieval
        """
        # Use settings or defaults
        self.llm_provider = llm_provider or Settings.LLM_PROVIDER
        self.llm_model = llm_model or Settings.LLM_MODEL
        self.use_embeddings = use_embeddings if use_embeddings is not None else Settings.ENABLE_EMBEDDINGS
        
        # Validate settings
        Settings.validate()
        
        logger.info(f"Initializing Customer Support Agent with {self.llm_provider}")
        
        # Initialize components
        self.llm_client = LLMClient(provider=self.llm_provider, model=self.llm_model)
        self.preprocessor = EmailPreprocessor()
        self.urgency_classifier = UrgencyClassifier(self.llm_client)
        self.topic_classifier = TopicClassifier(self.llm_client)
        self.knowledge_retriever = KnowledgeRetriever(
            kb_path=Settings.KNOWLEDGE_BASE_PATH,
            use_embeddings=self.use_embeddings
        )
        self.response_generator = ResponseGenerator(self.llm_client)
        self.escalation_engine = EscalationEngine()
        self.followup_scheduler = FollowUpScheduler()
        
        logger.info("All components initialized successfully")
    
    def process_email(self, incoming_email: IncomingEmail) -> ProcessedEmail:
        """
        Process customer email through complete pipeline.
        
        Pipeline steps:
        1. Preprocess email text
        2. Classify urgency and topic
        3. Retrieve relevant knowledge
        4. Generate response draft
        5. Make escalation decision
        6. Schedule follow-up if needed
        
        Args:
            incoming_email: IncomingEmail object
            
        Returns:
            ProcessedEmail with all analysis and decisions
        """
        start_time = time.time()
        logger.info(f"Processing email {incoming_email.email_id}: {incoming_email.subject}")
        
        try:
            # Step 1: Preprocess
            logger.debug("Step 1: Preprocessing email")
            cleaned_text = self.preprocessor.preprocess(incoming_email.body)
            metadata = self.preprocessor.extract_metadata(incoming_email.body)
            
            # Step 2: Classification
            logger.debug("Step 2: Classifying urgency and topic")
            urgency, urgency_conf = self.urgency_classifier.classify(
                cleaned_text, incoming_email.subject
            )
            topic, topic_conf = self.topic_classifier.classify(
                cleaned_text, incoming_email.subject
            )
            logger.info(f"  Urgency: {urgency.value} (confidence: {urgency_conf:.2f})")
            logger.info(f"  Topic: {topic.value} (confidence: {topic_conf:.2f})")
            
            # Step 3: Knowledge Retrieval
            logger.debug("Step 3: Retrieving knowledge base articles")
            kb_articles, kb_score = self.knowledge_retriever.retrieve(
                cleaned_text, topic.value, top_k=Settings.MAX_KB_ARTICLES
            )
            logger.info(f"  Retrieved {len(kb_articles)} articles (relevance: {kb_score:.2f})")
            
            # Step 4: Response Generation
            logger.debug("Step 4: Generating response")
            response_draft, tone = self.response_generator.generate(
                cleaned_text,
                incoming_email.subject,
                urgency,
                topic,
                kb_articles
            )
            logger.info(f"  Generated response with {tone} tone")
            
            # Step 5: Escalation Decision
            logger.debug("Step 5: Making escalation decision")
            decision, escalation_reason = self.escalation_engine.decide(
                urgency=urgency,
                topic=topic,
                urgency_confidence=urgency_conf,
                topic_confidence=topic_conf,
                knowledge_relevance=kb_score,
                email_text=cleaned_text
            )
            logger.info(f"  Decision: {decision.value}")
            if escalation_reason:
                logger.info(f"  Reason: {escalation_reason}")
            
            # Step 6: Follow-up Scheduling
            logger.debug("Step 6: Scheduling follow-up")
            followup_action, followup_time, followup_notes = self.followup_scheduler.schedule(
                decision, topic, response_draft
            )
            logger.info(f"  Follow-up: {followup_action.value}")
            
            # Calculate processing time
            processing_time = (time.time() - start_time) * 1000  # milliseconds
            
            # Build ProcessedEmail result
            result = ProcessedEmail(
                email_id=incoming_email.email_id,
                original_email=incoming_email,
                urgency=urgency,
                topic=topic,
                urgency_confidence=urgency_conf,
                topic_confidence=topic_conf,
                retrieved_knowledge=kb_articles,
                knowledge_relevance_score=kb_score,
                response_draft=response_draft,
                response_tone=tone,
                decision=decision,
                escalation_reason=escalation_reason,
                followup_action=followup_action,
                followup_scheduled_time=followup_time,
                followup_notes=followup_notes,
                processing_time_ms=processing_time
            )
            
            logger.info(f"Email {incoming_email.email_id} processed in {processing_time:.2f}ms")
            return result
            
        except Exception as e:
            logger.error(f"Error processing email {incoming_email.email_id}: {str(e)}")
            # Create a fallback processed email with error information
            processing_time = (time.time() - start_time) * 1000
            return ProcessedEmail(
                email_id=incoming_email.email_id,
                original_email=incoming_email,
                urgency=Urgency.MEDIUM,
                topic=Topic.TECHNICAL_ISSUE,
                urgency_confidence=0.0,
                topic_confidence=0.0,
                retrieved_knowledge=[],
                knowledge_relevance_score=0.0,
                response_draft=f"We apologize, but we encountered an error processing your request. Our team has been notified and will assist you shortly. Error: {str(e)}",
                response_tone="professional",
                decision=EscalationDecision.ESCALATE_TO_HUMAN,
                escalation_reason=f"Processing error: {str(e)}",
                followup_action=FollowUpAction.NONE,
                followup_scheduled_time=None,
                followup_notes="Manual review required due to processing error",
                processing_time_ms=processing_time
            )


def main():
    """Main entry point for CLI usage"""
    import argparse
    import json
    
    parser = argparse.ArgumentParser(description="AI Customer Support Agent")
    parser.add_argument(
        "--email-file",
        type=str,
        help="Path to JSON file with email data"
    )
    parser.add_argument(
        "--subject",
        type=str,
        help="Email subject"
    )
    parser.add_argument(
        "--body",
        type=str,
        help="Email body text"
    )
    parser.add_argument(
        "--sender",
        type=str,
        default="customer@example.com",
        help="Sender email address"
    )
    parser.add_argument(
        "--provider",
        type=str,
        choices=["openai", "anthropic", "gemini"],
        default=None,
        help="LLM provider (overrides settings)"
    )
    parser.add_argument(
        "--embeddings",
        action="store_true",
        help="Enable semantic search with embeddings"
    )
    
    args = parser.parse_args()
    
    try:
        # Initialize agent
        agent = CustomerSupportAgent(
            llm_provider=args.provider,
            use_embeddings=args.embeddings
        )
        
        # Create email from arguments or file
        if args.email_file:
            with open(args.email_file, 'r') as f:
                email_data = json.load(f)
            incoming_email = IncomingEmail(**email_data)
        elif args.subject and args.body:
            incoming_email = IncomingEmail(
                subject=args.subject,
                body=args.body,
                sender=args.sender
            )
        else:
            print("Error: Must provide either --email-file or both --subject and --body")
            sys.exit(1)
        
        # Process email
        result = agent.process_email(incoming_email)
        
        # Print results
        print("\n" + "="*80)
        print("PROCESSED EMAIL RESULT")
        print("="*80)
        print(f"\nEmail ID: {result.email_id}")
        print(f"Subject: {result.original_email.subject}")
        print(f"\n--- CLASSIFICATION ---")
        print(f"Urgency: {result.urgency.value.upper()} (confidence: {result.urgency_confidence:.0%})")
        print(f"Topic: {result.topic.value.upper()} (confidence: {result.topic_confidence:.0%})")
        print(f"\n--- RESPONSE DRAFT ---")
        print(result.response_draft)
        print(f"\nTone: {result.response_tone}")
        print(f"\n--- DECISION ---")
        print(f"Action: {result.decision.value.upper()}")
        if result.escalation_reason:
            print(f"Reason: {result.escalation_reason}")
        print(f"\n--- FOLLOW-UP ---")
        print(f"Action: {result.followup_action.value}")
        if result.followup_scheduled_time:
            print(f"Scheduled: {result.followup_scheduled_time}")
        if result.followup_notes:
            print(f"Notes: {result.followup_notes}")
        print(f"\nProcessing time: {result.processing_time_ms:.2f}ms")
        print("="*80 + "\n")
        
    except Exception as e:
        print(f"Error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()