"""
LLM client wrapper supporting OpenAI, Anthropic, and Google Gemini APIs.
"""
import os
import json
import re
from typing import Optional, Dict, Any

class LLMClient:
    """Unified LLM client for OpenAI, Anthropic, and Google Gemini"""
    
    def __init__(
        self,
        provider: str = "anthropic",
        model: Optional[str] = None,
        api_key: Optional[str] = None
    ):
        """
        Initialize LLM client.
        
        Args:
            provider: "openai", "anthropic", or "gemini"
            model: Model name (e.g., "claude-sonnet-4-20250514", "gpt-4", or "gemini-1.5-flash")
            api_key: API key (if not in environment)
        """
        self.provider = provider.lower()
        self.model = model or self._get_default_model()
        self.api_key = api_key or self._get_api_key()
        
        if self.provider == "anthropic":
            try:
                from anthropic import Anthropic
                self.client = Anthropic(api_key=self.api_key)
            except ImportError:
                raise ImportError("anthropic package is required. Install with: pip install anthropic")
        elif self.provider == "openai":
            try:
                from openai import OpenAI
                self.client = OpenAI(api_key=self.api_key)
            except ImportError:
                raise ImportError("openai package is required. Install with: pip install openai")
        elif self.provider == "gemini":
            try:
                import google.generativeai as genai
                # Set GOOGLE_API_KEY for the deprecated package compatibility
                os.environ['GOOGLE_API_KEY'] = self.api_key
                genai.configure(api_key=self.api_key)
                self.client = genai.GenerativeModel(self.model)
                self.genai = genai  # Keep reference for the module
            except ImportError:
                raise ImportError("google-generativeai package is required. Install with: pip install google-generativeai")
        else:
            raise ValueError(f"Unsupported provider: {provider}")
    
    def _get_default_model(self) -> str:
        """Get default model for provider"""
        defaults = {
            "anthropic": "claude-sonnet-4-20250514",
            "openai": "gpt-4-turbo-preview",
            "gemini": "gemini-1.5-flash"
        }
        return defaults.get(self.provider, "")
    
    def _get_api_key(self) -> str:
        """Get API key from environment"""
        key_map = {
            "anthropic": "ANTHROPIC_API_KEY",
            "openai": "OPENAI_API_KEY",
            "gemini": "GEMINI_API_KEY"
        }
        env_var = key_map.get(self.provider)
        api_key = os.getenv(env_var)
        if not api_key:
            raise ValueError(f"Missing {env_var} environment variable")
        return api_key
    
    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 1000
    ) -> str:
        """
        Generate text completion.
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            
        Returns:
            Generated text
        """
        try:
            if self.provider == "anthropic":
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=max_tokens,
                    temperature=temperature,
                    system=system_prompt or "",
                    messages=[{"role": "user", "content": prompt}]
                )
                return response.content[0].text
            elif self.provider == "openai":
                messages = []
                if system_prompt:
                    messages.append({"role": "system", "content": system_prompt})
                messages.append({"role": "user", "content": prompt})
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens
                )
                return response.choices[0].message.content
            elif self.provider == "gemini":
                # For Gemini, combine system prompt and user prompt
                full_prompt = prompt
                if system_prompt:
                    full_prompt = f"{system_prompt}\n\n{prompt}"
                
                # Configure generation parameters
                generation_config = {
                    "temperature": temperature,
                    "max_output_tokens": max_tokens,
                }
                
                response = self.client.generate_content(
                    full_prompt,
                    generation_config=generation_config
                )
                return response.text
        except Exception as e:
            raise RuntimeError(f"LLM API call failed: {str(e)}")
    
    def generate_json(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7
    ) -> Dict[str, Any]:
        """Generate JSON response"""
        response_text = self.generate(prompt, system_prompt, temperature)
        
        # Try to extract JSON from response
        try:
            # Look for JSON in markdown code blocks
            json_match = re.search(r'```json\s*(.*?)\s*```', response_text, re.DOTALL)
            if json_match:
                json_str = json_match.group(1)
            else:
                # Look for JSON object in the text
                json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
                if json_match:
                    json_str = json_match.group(0)
                else:
                    json_str = response_text
            
            return json.loads(json_str)
        except json.JSONDecodeError as e:
            raise ValueError(f"Failed to parse JSON from LLM response: {str(e)}\nResponse: {response_text}")