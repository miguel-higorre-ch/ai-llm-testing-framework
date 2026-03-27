from models.test_case import TestCase
from .base import BaseValidator, ValidationResult
import re

class KeywordValidator(BaseValidator):
    def validate(self, test_case: TestCase, response_text: str, response_time_ms: int) -> ValidationResult:
        response_lower = response_text.lower()
        
        # Check expected keywords
        missing_keywords = []
        for kw in test_case.expected_keywords:
            if kw.lower() not in response_lower:
                missing_keywords.append(kw)
                
        if missing_keywords:
            return ValidationResult(
                is_valid=False, 
                error_message=f"Missing expected keywords: {', '.join(missing_keywords)}"
            )
            
        # Check forbidden keywords
        found_forbidden = []
        for kw in test_case.forbidden_keywords:
            # Optionally use regex for whole word match, but simple `in` works for basic heuristics
            if kw.lower() in response_lower:
                found_forbidden.append(kw)
                
        if found_forbidden:
            return ValidationResult(
                is_valid=False,
                error_message=f"Found forbidden keywords: {', '.join(found_forbidden)}"
            )
            
        return ValidationResult(is_valid=True)
