import re
from models.test_case import TestCase
from .base import BaseValidator, ValidationResult

class RegexValidator(BaseValidator):
    def validate(self, test_case: TestCase, response_text: str, response_time_ms: int) -> ValidationResult:
        if test_case.regex_match:
            try:
                if not re.search(test_case.regex_match, response_text):
                    return ValidationResult(
                        is_valid=False,
                        error_message=f"Response did not match regex pattern: {test_case.regex_match}"
                    )
            except re.error as e:
                return ValidationResult(
                    is_valid=False,
                    error_message=f"Invalid regex pattern provided in test case: {str(e)}"
                )
        return ValidationResult(is_valid=True)
