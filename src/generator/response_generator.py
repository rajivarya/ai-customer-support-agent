"""
LLM-based response generation with tone adaptation.
"""
from typing import List
from ..models.enums import Urgency, Topic
from ..utils.llm_client import LLMClient

class ResponseGenerator:
    """Generates customer-facing email responses"""
    
    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client
    
    def generate(
        self,
        email_text: str,
        subject: str,
        urgency: Urgency,
        topic: Topic,
        knowledge_articles: List[str]
    ) -> tuple[str, str]:
        """
        Generate professional, empathetic response.
        
        Response requirements:
        1. Acknowledge the customer's concern
        2. Provide helpful information from knowledge base
        3. Be specific and actionable
        4. Adapt tone to urgency:
           - HIGH: Immediate, reassuring, action-oriented
           - MEDIUM: Professional, helpful, clear
           - LOW: Friendly, informative, conversational
        5. Avoid hallucinations - only use provided knowledge
        6. If uncertain, acknowledge and offer escalation
        
        Args:
            email_text: Customer's email
            subject: Email subject
            urgency: Classified urgency
            topic: Classified topic
            knowledge_articles: Retrieved KB articles
            
        Returns:
            Tuple of (response_draft, tone_description)
        """
        # Build LLM prompt with context and guidelines
        prompt = self._build_prompt(email_text, subject, urgency, topic, knowledge_articles)
        
        try:
            # Generate response
            response = self.llm_client.generate(
                prompt=prompt,
                system_prompt=self._get_system_prompt(urgency),
                temperature=0.7,
                max_tokens=800
            )
            
            # Clean up response
            response = self._clean_response(response)
            
            # Determine tone
            tone = self._determine_tone(urgency)
            
            return response, tone
            
        except Exception as e:
            # Fallback response if generation fails
            return self._generate_fallback_response(urgency, topic), self._determine_tone(urgency)
    
    def _build_prompt(self, email_text: str, subject: str, urgency: Urgency, 
                     topic: Topic, knowledge_articles: List[str]) -> str:
        """Build the main prompt for response generation"""
        
        kb_section = self._format_kb_articles(knowledge_articles)
        
        prompt = f"""
        Generate a professional customer support response to this email:
        
        CUSTOMER EMAIL:
        Subject: {subject}
        Body: {email_text}
        
        CLASSIFICATION:
        - Urgency: {urgency.value}
        - Topic: {topic.value}
        
        KNOWLEDGE BASE INFORMATION:
        {kb_section}
        
        RESPONSE GUIDELINES:
        1. Start with a proper greeting and acknowledge their specific issue
        2. Use the knowledge base information to provide helpful, accurate guidance
        3. Be specific and actionable - give clear steps they can take
        4. Only use information from the knowledge base above - do not make up facts
        5. If the knowledge base doesn't fully address their issue, acknowledge this
        6. End appropriately based on urgency and topic
        7. Keep the response concise (2-4 paragraphs maximum)
        8. {self._get_tone_specific_guidelines(urgency)}
        
        Generate the response now:
        """
        
        return prompt
    
    def _get_system_prompt(self, urgency: Urgency) -> str:
        """Get system prompt based on urgency"""
        base_prompt = "You are a professional customer support agent. Write clear, helpful, and empathetic responses."
        
        urgency_specific = {
            Urgency.HIGH: "This is a high-urgency situation. Be immediate, reassuring, and action-oriented. Show genuine concern and commitment to rapid resolution.",
            Urgency.MEDIUM: "This is a standard support request. Be professional, thorough, and helpful. Provide clear guidance and next steps.",
            Urgency.LOW: "This is a low-urgency inquiry. Be friendly, informative, and conversational. Be helpful and engaging."
        }
        
        return f"{base_prompt} {urgency_specific.get(urgency, '')}"
    
    def _get_tone_specific_guidelines(self, urgency: Urgency) -> str:
        """Get tone-specific guidelines"""
        guidelines = {
            Urgency.HIGH: "Show urgency and empathy. Use phrases like 'I understand this is urgent' and 'I'm prioritizing this'.",
            Urgency.MEDIUM: "Be professional and supportive. Use clear, straightforward language.",
            Urgency.LOW: "Be friendly and approachable. Use a conversational tone while remaining helpful."
        }
        return guidelines.get(urgency, "")
    
    def _format_kb_articles(self, articles: List[str]) -> str:
        """Format knowledge base articles for the prompt"""
        if not articles:
            return "No specific knowledge base articles are available for this topic."
        
        formatted = "Relevant Information:\n"
        for i, article in enumerate(articles, 1):
            formatted += f"{i}. {article}\n"
        
        return formatted
    
    def _clean_response(self, response: str) -> str:
        """Clean and format the generated response"""
        # Remove any markdown formatting
        response = response.replace('**', '').replace('*', '')
        
        # Remove excessive whitespace
        lines = response.strip().split('\n')
        cleaned_lines = []
        for line in lines:
            line = line.strip()
            if line:  # Skip empty lines
                cleaned_lines.append(line)
        
        return '\n'.join(cleaned_lines)
    
    def _determine_tone(self, urgency: Urgency) -> str:
        """Determine tone description based on urgency"""
        tone_map = {
            Urgency.HIGH: "urgent and empathetic",
            Urgency.MEDIUM: "professional and helpful", 
            Urgency.LOW: "friendly and conversational"
        }
        return tone_map.get(urgency, "professional")
    
    def _generate_fallback_response(self, urgency: Urgency, topic: Topic) -> str:
        """Generate a fallback response if LLM fails"""
        fallback_responses = {
            Topic.ACCOUNT: "Thank you for reaching out about your account issue. I understand you're having trouble accessing your account. Our team is here to help resolve this for you. Could you please provide more details about the specific issue you're experiencing?",
            Topic.BILLING: "Thank you for contacting us about your billing concern. I understand this is important and I'm here to help. Our billing team will review your account and get back to you shortly with a resolution.",
            Topic.BUG: "I'm sorry to hear you're experiencing a technical issue. Thank you for bringing this to our attention. Our technical team will investigate this problem and work on a solution.",
            Topic.FEATURE_REQUEST: "Thank you for your suggestion! We appreciate you taking the time to share your ideas for improving our service. I've passed your feedback along to our product team for consideration.",
            Topic.TECHNICAL_ISSUE: "Thank you for reaching out about this technical issue. I understand this may be affecting your work, and I'm here to help. Our technical team will investigate and provide assistance."
        }
        
        base_response = fallback_responses.get(topic, "Thank you for contacting our support team. I'm here to help resolve your issue.")
        
        urgency_addition = {
            Urgency.HIGH: " I understand this is urgent, and we're prioritizing your request.",
            Urgency.MEDIUM: " We'll work to resolve this for you as quickly as possible.",
            Urgency.LOW: " We appreciate your patience as we look into this."
        }
        
        return base_response + urgency_addition.get(urgency, "")