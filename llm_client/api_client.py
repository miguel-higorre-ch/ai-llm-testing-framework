import time
import requests
from typing import Tuple
from tenacity import retry, wait_exponential, stop_after_attempt, retry_if_exception_type
from .base import BaseLLMClient

class APILLMClient(BaseLLMClient):
    """An LLM client for interacting with an OpenAI-compatible API."""

    def __init__(self, api_url: str, api_key: str, model: str = "gpt-3.5-turbo"):
        self.api_url = api_url
        self.api_key = api_key
        self.model = model

    @retry(
        wait=wait_exponential(multiplier=1, min=2, max=10),
        stop=stop_after_attempt(3),
        retry=retry_if_exception_type(requests.RequestException)
    )
    def generate_response(self, prompt: str) -> Tuple[str, int]:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}]
        }
        
        start_time = time.time()
        
        response = requests.post(self.api_url, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        
        end_time = time.time()
        response_time_ms = int((end_time - start_time) * 1000)
        
        try:
            data = response.json()
        except Exception as e:
            raise ValueError(f"Failed to parse API response as JSON. Status code: {response.status_code}. Response text: {response.text[:200]}") from e
        
        # Extract response text assuming OpenAI response format
        try:
            response_text = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError) as e:
            raise ValueError(f"Unexpected API response structure: {data}") from e
            
        return response_text, response_time_ms
