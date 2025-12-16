"""LLM client for document processing"""

import os
from typing import Dict, List, Optional, Any
import logging

logger = logging.getLogger(__name__)


class LLMClient:
    """
    Unified client for multiple LLM providers.
    Supports OpenAI, Anthropic, and custom providers.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize LLM client with configuration.
        
        Args:
            config: Configuration dictionary
        """
        self.config = config
        self.llm_config = config.get('llm', {})
        self.provider = self.llm_config.get('provider', 'openai')
        self.model = self.llm_config.get('model', 'gpt-4')
        self.temperature = self.llm_config.get('temperature', 0.7)
        self.max_tokens = self.llm_config.get('max_tokens', 2000)
        self.enabled = self.llm_config.get('enabled', True)
        
        if not self.enabled:
            logger.info("LLM processing is disabled")
            return
        
        # Initialize the appropriate client
        if self.provider == 'openai':
            self._init_openai()
        elif self.provider == 'anthropic':
            self._init_anthropic()
        elif self.provider == 'gemini':
            self._init_gemini()
        else:
            raise ValueError(f"Unsupported LLM provider: {self.provider}")
    
    def _init_openai(self) -> None:
        """Initialize OpenAI client."""
        try:
            import openai
            api_key = self.llm_config.get('openai_api_key') or os.getenv('OPENAI_API_KEY')
            if not api_key:
                raise ValueError("OpenAI API key not found")
            openai.api_key = api_key
            self.client = openai
            logger.info(f"OpenAI client initialized (model: {self.model})")
        except ImportError:
            raise ImportError("openai package not installed. Run: pip install openai")
    
    def _init_anthropic(self) -> None:
        """Initialize Anthropic client."""
        try:
            import anthropic
            api_key = self.llm_config.get('anthropic_api_key') or os.getenv('ANTHROPIC_API_KEY')
            if not api_key:
                raise ValueError("Anthropic API key not found")
            self.client = anthropic.Anthropic(api_key=api_key)
            logger.info(f"Anthropic client initialized (model: {self.model})")
        except ImportError:
            raise ImportError("anthropic package not installed. Run: pip install anthropic")
    
    def _init_gemini(self) -> None:
        """Initialize Google Gemini client."""
        try:
            import google.generativeai as genai
            api_key = self.llm_config.get('gemini_api_key') or os.getenv('GEMINI_API_KEY')
            if not api_key:
                raise ValueError("Gemini API key not found")
            genai.configure(api_key=api_key)
            self.client = genai.GenerativeModel(self.model)
            logger.info(f"Gemini client initialized (model: {self.model})")
        except ImportError:
            raise ImportError("google-generativeai package not installed. Run: pip install google-generativeai")
    
    def complete(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        Get completion from LLM.
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt
            
        Returns:
            LLM response text
        """
        if not self.enabled:
            logger.warning("LLM disabled, returning empty response")
            return ""
        
        try:
            if self.provider == 'openai':
                return self._complete_openai(prompt, system_prompt)
            elif self.provider == 'anthropic':
                return self._complete_anthropic(prompt, system_prompt)
            elif self.provider == 'gemini':
                return self._complete_gemini(prompt, system_prompt)
            else:
                return ""
        except Exception as e:
            logger.error(f"LLM completion failed: {e}")
            raise
    
    def _complete_openai(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Get completion from OpenAI."""
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        response = self.client.ChatCompletion.create(
            model=self.model,
            messages=messages,
            temperature=self.temperature,
            max_tokens=self.max_tokens
        )
        
        if not hasattr(response, 'choices') or not response.choices:
            raise ValueError("OpenAI response has no choices")
        return response.choices[0].message.content
    
    def _complete_anthropic(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Get completion from Anthropic."""
        message = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            temperature=self.temperature,
            system=system_prompt if system_prompt else "",
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        
        if not hasattr(message, 'content') or not message.content:
            raise ValueError("Anthropic response has no content")
        return message.content[0].text
    
    def _complete_gemini(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Get completion from Google Gemini."""
        # Combine system prompt and user prompt for Gemini
        full_prompt = prompt
        if system_prompt:
            full_prompt = f"{system_prompt}\n\n{prompt}"
        
        response = self.client.generate_content(
            full_prompt,
            generation_config={
                'temperature': self.temperature,
                'max_output_tokens': self.max_tokens,
            }
        )
        
        if not hasattr(response, 'text'):
            raise ValueError("Gemini response has no text attribute")
        return response.text
    
    def chat(self, messages: List[Dict[str, str]]) -> str:
        """
        Multi-turn chat completion.
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            
        Returns:
            LLM response text
        """
        if not self.enabled:
            logger.warning("LLM disabled, returning empty response")
            return ""
        
        try:
            if self.provider == 'openai':
                response = self.client.ChatCompletion.create(
                    model=self.model,
                    messages=messages,
                    temperature=self.temperature,
                    max_tokens=self.max_tokens
                )
                if not hasattr(response, 'choices') or not response.choices:
                    raise ValueError("OpenAI chat response has no choices")
                return response.choices[0].message.content
            
            elif self.provider == 'anthropic':
                # Convert OpenAI-style messages to Anthropic format
                system = None
                anthropic_messages = []
                for msg in messages:
                    if msg['role'] == 'system':
                        system = msg['content']
                    else:
                        anthropic_messages.append({
                            'role': msg['role'],
                            'content': msg['content']
                        })
                
                message = self.client.messages.create(
                    model=self.model,
                    max_tokens=self.max_tokens,
                    temperature=self.temperature,
                    system=system if system else "",
                    messages=anthropic_messages
                )
                
                if not hasattr(message, 'content') or not message.content:
                    raise ValueError("Anthropic chat response has no content")
                return message.content[0].text
            
            elif self.provider == 'gemini':
                # Convert messages to Gemini chat format
                chat = self.client.start_chat(history=[])
                
                # Build conversation history
                response = None
                for msg in messages:
                    if msg['role'] == 'system':
                        # Prepend system message to first user message
                        continue
                    elif msg['role'] == 'user':
                        response = chat.send_message(
                            msg['content'],
                            generation_config={
                                'temperature': self.temperature,
                                'max_output_tokens': self.max_tokens,
                            }
                        )
                
                if response:
                    if not hasattr(response, 'text'):
                        raise ValueError("Gemini chat response has no text attribute")
                    return response.text
                return ""
            else:
                return ""
        except Exception as e:
            logger.error(f"LLM chat failed: {e}")
            raise
