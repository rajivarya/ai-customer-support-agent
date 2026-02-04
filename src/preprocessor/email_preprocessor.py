"""
Email preprocessing: sanitization, normalization, and cleaning.
"""
import re
from typing import Dict, List

class EmailPreprocessor:
    """Preprocesses raw email text for analysis"""
    
    def __init__(self):
        # Common email signature patterns
        self.signature_patterns = [
            r'--\s*\n.*?(?=\n\n|\Z)',  # Standard signature delimiter
            r'Best regards,.*?(?=\n\n|\Z)',
            r'Regards,.*?(?=\n\n|\Z)',
            r'Sincerely,.*?(?=\n\n|\Z)',
            r'Thanks,.*?(?=\n\n|\Z)',
            r'Thank you,.*?(?=\n\n|\Z)',
            r'Cheers,.*?(?=\n\n|\Z)',
            r'Sent from my.*?(?=\n\n|\Z)',  # Mobile signatures
            r'Get Outlook.*?(?=\n\n|\Z)',  # Outlook signatures
        ]
        
        # HTML tag patterns
        self.html_patterns = [
            r'<[^>]+>',  # General HTML tags
            r'&nbsp;',   # Non-breaking spaces
            r'&amp;',    # Ampersand
            r'&lt;',     # Less than
            r'&gt;',     # Greater than
            r'&quot;',   # Quote
        ]
    
    def preprocess(self, email_text: str) -> str:
        """
        Clean and normalize email text.
        
        Steps:
        1. Remove excessive whitespace
        2. Normalize line breaks
        3. Remove email signatures (common patterns)
        4. Strip HTML if present (basic)
        5. Normalize case for certain keywords
        
        Args:
            email_text: Raw email body text
            
        Returns:
            Cleaned email text
        """
        if not email_text:
            return ""
        
        # Step 1: Remove HTML tags and entities
        cleaned = email_text
        for pattern in self.html_patterns:
            cleaned = re.sub(pattern, ' ', cleaned, flags=re.IGNORECASE)
        
        # Step 2: Remove email signatures
        for pattern in self.signature_patterns:
            cleaned = re.sub(pattern, '', cleaned, flags=re.DOTALL | re.IGNORECASE)
        
        # Step 3: Normalize whitespace
        cleaned = re.sub(r'\s+', ' ', cleaned)  # Multiple spaces to single space
        cleaned = re.sub(r'\n\s*\n', '\n\n', cleaned)  # Normalize paragraph breaks
        
        # Step 4: Clean up leading/trailing whitespace
        cleaned = cleaned.strip()
        
        # Step 5: Normalize important keywords (keep case for proper nouns)
        # Convert urgency indicators to lowercase for consistent matching
        urgency_keywords = ['urgent', 'emergency', 'critical', 'immediately', 'asap']
        for keyword in urgency_keywords:
            cleaned = re.sub(rf'\b{keyword}\b', keyword.lower(), cleaned, flags=re.IGNORECASE)
        
        return cleaned
    
    def extract_metadata(self, email_text: str) -> Dict[str, any]:
        """
        Extract metadata like URLs, error codes, product mentions.
        
        Returns dict with:
        - urls: List of URLs found
        - error_codes: List of error codes (e.g., 504, 500)
        - product_mentions: Mentioned products/features
        - sentiment_indicators: Keywords indicating frustration, urgency
        """
        metadata = {
            'urls': [],
            'error_codes': [],
            'product_mentions': [],
            'sentiment_indicators': []
        }
        
        # Extract URLs
        url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+|www\.[^\s<>"{}|\\^`\[\]]+'
        metadata['urls'] = re.findall(url_pattern, email_text, re.IGNORECASE)
        
        # Extract error codes (HTTP status codes, common error numbers)
        error_code_pattern = r'\b(?:[1-5]\d{2}|error\s+\d+|code\s+\d+)\b'
        metadata['error_codes'] = re.findall(error_code_pattern, email_text, re.IGNORECASE)
        
        # Extract product/feature mentions (common software terms)
        product_keywords = [
            'api', 'integration', 'export', 'import', 'login', 'password',
            'subscription', 'billing', 'payment', 'mobile app', 'dashboard',
            'dark mode', 'pdf', 'csv', 'timeout', 'crash', 'bug'
        ]
        
        text_lower = email_text.lower()
        for keyword in product_keywords:
            if keyword in text_lower:
                metadata['product_mentions'].append(keyword)
        
        # Extract sentiment indicators (frustration, urgency, satisfaction)
        frustration_keywords = [
            'frustrated', 'angry', 'upset', 'annoyed', 'disappointed',
            'terrible', 'awful', 'useless', 'broken', 'doesn\'t work'
        ]
        
        urgency_keywords = [
            'urgent', 'emergency', 'critical', 'immediately', 'asap',
            'right away', 'need help', 'can\'t wait', 'blocking'
        ]
        
        satisfaction_keywords = [
            'love', 'great', 'excellent', 'amazing', 'perfect',
            'works well', 'helpful', 'thank you', 'appreciate'
        ]
        
        for keyword in frustration_keywords:
            if keyword in text_lower:
                metadata['sentiment_indicators'].append(f"frustration:{keyword}")
        
        for keyword in urgency_keywords:
            if keyword in text_lower:
                metadata['sentiment_indicators'].append(f"urgency:{keyword}")
        
        for keyword in satisfaction_keywords:
            if keyword in text_lower:
                metadata['sentiment_indicators'].append(f"satisfaction:{keyword}")
        
        return metadata