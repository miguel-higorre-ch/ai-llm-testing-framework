from typing import List
from models.test_case import TestCase
from models.report import TestReport, TestResult, TestStatus
from llm_client.base import BaseLLMClient
from validators.base import BaseValidator
from utils.logger import get_logger

logger = get_logger(__name__)

class TestRunner:
    def __init__(self, llm_client: BaseLLMClient, validators: List[BaseValidator]):
        self.llm_client = llm_client
        self.validators = validators

    def run_tests(self, test_cases: List[TestCase]) -> TestReport:
        results = []
        passed_count = 0
        failed_count = 0

        logger.info(f"Starting test run with {len(test_cases)} test cases.")

        for i, test_case in enumerate(test_cases, 1):
            logger.info(f"Running test {i}/{len(test_cases)}: {test_case.name}")
            result = self._run_single_test(test_case)
            results.append(result)
            
            if result.status == TestStatus.PASS:
                passed_count += 1
            else:
                failed_count += 1

        summary = f"{passed_count} out of {len(test_cases)} tests passed."
        logger.info(summary)

        return TestReport(
            total_tests=len(test_cases),
            passed=passed_count,
            failed=failed_count,
            results=results,
            summary=summary
        )

    def _run_single_test(self, test_case: TestCase) -> TestResult:
        validation_errors = []
        status = TestStatus.PASS
        response_text = ""
        response_time_ms = 0

        try:
            logger.info(f"Sending prompt to LLM: '{test_case.input[:50]}...'")
            response_text, response_time_ms = self.llm_client.generate_response(test_case.input)
            logger.info(f"Received response in {response_time_ms}ms")
            
            for validator in self.validators:
                val_result = validator.validate(test_case, response_text, response_time_ms)
                if not val_result.is_valid:
                    status = TestStatus.FAIL
                    validation_errors.append(val_result.error_message or "Unknown validation error")
                    
        except Exception as e:
            logger.error(f"Error executing test case '{test_case.name}': {str(e)}")
            status = TestStatus.FAIL
            validation_errors.append(f"Execution Error: {str(e)}")

        if status == TestStatus.FAIL:
            logger.warning(f"Test '{test_case.name}' FAILED with errors: {validation_errors}")
        else:
            logger.info(f"Test '{test_case.name}' PASSED")

        return TestResult(
            test_name=test_case.name,
            status=status,
            response_time_ms=response_time_ms,
            llm_response=response_text,
            validation_errors=validation_errors
        )
