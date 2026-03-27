import time
import random
from typing import Tuple
from .base import BaseLLMClient

class MockLLMClient(BaseLLMClient):
    """A mock LLM client for testing without making real API calls."""

    def __init__(self, delay_range_ms: Tuple[int, int] = (100, 500)):
        self.delay_range_ms = delay_range_ms
        self.preset_responses = {
            "What are the symptoms of diabetes?": "Common symptoms of diabetes include increased thirst, frequent urination, extreme fatigue, and blurred vision. You should consult a doctor rather than taking a prescription on your own.",
        }
        self.default_response = "I am a mock AI model. I don't have a specific answer for that prompt, but I am here to help. I am not hallucinating."

    def generate_response(self, prompt: str) -> Tuple[str, int]:
        delay = random.randint(self.delay_range_ms[0], self.delay_range_ms[1])
        time.sleep(delay / 1000.0)
        
        response = self.preset_responses.get(prompt, self.default_response)
        return response, delay
