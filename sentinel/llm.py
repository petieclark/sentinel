"""LLM client wrapper for LM Studio / Ollama"""
from typing import Optional
import requests
from openai import OpenAI


class LocalLLM:
    """Wrapper for local LLM inference via OpenAI-compatible API"""
    
    def __init__(self, endpoint: str, model: str, temperature: float = 0.7, 
                 max_tokens: int = 2000, timeout: int = 120):
        self.endpoint = endpoint
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.timeout = timeout
        self.client = OpenAI(base_url=endpoint, api_key="not-needed")
    
    def chat(self, messages: list[dict], temperature: Optional[float] = None) -> str:
        """Send chat completion request to local LLM"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature or self.temperature,
                max_tokens=self.max_tokens,
                timeout=self.timeout
            )
            return response.choices[0].message.content
        except Exception as e:
            raise RuntimeError(f"LLM request failed: {e}")
    
    def is_available(self) -> bool:
        """Check if LLM endpoint is reachable"""
        try:
            response = requests.get(f"{self.endpoint}/models", timeout=5)
            return response.status_code == 200
        except:
            return False
