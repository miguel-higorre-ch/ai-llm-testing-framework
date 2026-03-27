from abc import ABC, abstractmethod
from typing import Tuple

class BaseLLMClient(ABC):
    """Abstract base class for LLM clients."""

    @abstractmethod
    def generate_response(self, prompt: str) -> Tuple[str, int]:
        """
        Sends a prompt to the LLM and returns the response and the response time.
        
        Args:
            prompt (str): The input prompt for the LLM.
            
        Returns:
            Tuple[str, int]: A tuple containing the response text and the response time in milliseconds.
        """
        pass
