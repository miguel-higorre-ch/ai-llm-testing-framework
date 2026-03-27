import argparse
import json
import os
import sys
from typing import List

from models.test_case import TestCase
from llm_client.mock_client import MockLLMClient
from llm_client.api_client import APILLMClient
from validators.keyword import KeywordValidator
from validators.regex import RegexValidator
from validators.time_threshold import TimeThresholdValidator
from validators.hallucination import HallucinationValidator
from test_runner.runner import TestRunner
from test_runner.reporter import Reporter
from utils.logger import get_logger

logger = get_logger(__name__)

def load_test_cases(file_path: str) -> List[TestCase]:
    if not os.path.exists(file_path):
        logger.error(f"Test file not found: {file_path}")
        return None
        
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        if not isinstance(data, list):
            # If a single object is provided, wrap it in a list
            data = [data]
            
        test_cases = [TestCase(**item) for item in data]
        return test_cases
    except Exception as e:
        logger.error(f"Failed to load test cases from {file_path}: {e}")
        return None

def run_cli(args_list: List[str] = None) -> int:
    parser = argparse.ArgumentParser(description="AI LLM Testing Framework")
    parser.add_argument("--test-file", type=str, required=True, help="Path to the JSON file containing test cases")
    parser.add_argument("--mock", action="store_true", help="Use the mock LLM client instead of a real API")
    parser.add_argument("--api-key", type=str, help="API key for the LLM provider (required if not using --mock)")
    parser.add_argument("--api-url", type=str, default="https://api.openai.com/v1/chat/completions", help="API Endpoint URL")
    parser.add_argument("--model", type=str, default="gpt-3.5-turbo", help="Model name to use")
    parser.add_argument("--output-dir", type=str, default="reports", help="Directory to save test reports")

    args = parser.parse_args(args_list)

    # Setup LLM Client
    if args.mock:
        logger.info("Using Mock LLM Client")
        llm_client = MockLLMClient()
    else:
        if not args.api_key:
            api_key = os.environ.get("OPENAI_API_KEY")
            if not api_key:
                logger.error("API Key must be provided via --api-key or OPENAI_API_KEY environment variable when not using --mock")
                return 1
            args.api_key = api_key
            
        logger.info(f"Using API LLM Client (URL: {args.api_url}, Model: {args.model})")
        llm_client = APILLMClient(api_url=args.api_url, api_key=args.api_key, model=args.model)

    # Setup Validators
    validators = [
        KeywordValidator(),
        RegexValidator(),
        TimeThresholdValidator(),
        HallucinationValidator()
    ]

    # Load Test Cases
    test_cases = load_test_cases(args.test_file)
    if not test_cases:
        return 1

    # Run Tests
    runner = TestRunner(llm_client=llm_client, validators=validators)
    report = runner.run_tests(test_cases)

    # Generate Report
    reporter = Reporter(output_dir=args.output_dir)
    report_file = reporter.generate_report(report)
    
    # Return code 1 if any test failed
    if report.failed > 0:
        logger.warning(f"Test run completed with {report.failed} failures. See report: {report_file}")
        return 1
    else:
        logger.info(f"All tests passed successfully! See report: {report_file}")
        return 0

def main():
    sys.exit(run_cli())

if __name__ == "__main__":
    main()
