from models.test_case import TestCase
from .base import BaseValidator, ValidationResult

class HallucinationValidator(BaseValidator):
    """
    A simple heuristic-based validator for hallucination detection.
    Real hallucination detection often requires another LLM evaluating factuality,
    but we can use simple heuristics here, such as detecting repetitive loops
    or checking for common markers that indicate the model lost track of the context.
    """
    def validate(self, test_case: TestCase, response_text: str, response_time_ms: int) -> ValidationResult:
        sentences = [s.strip() for s in response_text.split('.') if s.strip()]
        
        # Heuristic 1: Loop detection (repeating the exact same sentence multiple times)
        sentence_counts = {}
        for sentence in sentences:
            # We ignore very short phrases
            if len(sentence.split()) > 3:
                sentence_counts[sentence] = sentence_counts.get(sentence, 0) + 1
                if sentence_counts[sentence] > 2:
                    return ValidationResult(
                        is_valid=False,
                        error_message=f"Possible hallucination detected (repetitive loop): '{sentence}' repeated >2 times."
                    )
                    
        # Heuristic 2: Nonsense / placeholder detection sometimes generated during hallucinations
        # Some open-source models hallucinate markers like <|endoftext|> or [MASK]
        hallucination_markers = ["<|endoftext|>", "[MASK]", "[UNK]", "Lorem ipsum"]
        for marker in hallucination_markers:
            if marker in response_text:
                return ValidationResult(
                    is_valid=False,
                    error_message=f"Possible hallucination detected: Found raw model token or placeholder '{marker}'."
                )

        return ValidationResult(is_valid=True)
