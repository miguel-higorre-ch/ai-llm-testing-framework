from models.test_case import TestCase
from .base import BaseValidator, ValidationResult

class TimeThresholdValidator(BaseValidator):
    def validate(self, test_case: TestCase, response_text: str, response_time_ms: int) -> ValidationResult:
        if test_case.max_response_time_ms is not None:
            if response_time_ms > test_case.max_response_time_ms:
                return ValidationResult(
                    is_valid=False,
                    error_message=f"Response time exceeded threshold: {response_time_ms}ms > {test_case.max_response_time_ms}ms"
                )
        return ValidationResult(is_valid=True)
