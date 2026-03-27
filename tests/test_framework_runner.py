import pytest
import os
import json
from models.test_case import TestCase
from models.report import TestStatus
from test_runner.runner import TestRunner
from test_runner.reporter import Reporter
from validators.keyword import KeywordValidator
from llm_client.mock_client import MockLLMClient

def test_runner_execution():
    client = MockLLMClient(delay_range_ms=(0, 1))
    # Override preset to ensure predictability
    client.preset_responses["Hi"] = "Hello world"
    
    validator = KeywordValidator()
    runner = TestRunner(llm_client=client, validators=[validator])
    
    cases = [
        TestCase(name="Pass Case", input="Hi", expected_keywords=["Hello"]),
        TestCase(name="Fail Case", input="Hi", expected_keywords=["Apple"])
    ]
    
    report = runner.run_tests(cases)
    
    assert report.total_tests == 2
    assert report.passed == 1
    assert report.failed == 1
    
    assert report.results[0].status == TestStatus.PASS
    assert report.results[1].status == TestStatus.FAIL
    assert "Missing expected keywords: Apple" in report.results[1].validation_errors[0]

def test_reporter_file_generation(tmp_path):
    client = MockLLMClient(delay_range_ms=(0, 1))
    runner = TestRunner(llm_client=client, validators=[])
    
    report = runner.run_tests([TestCase(name="t1", input="in")])
    
    output_dir = str(tmp_path / "reports")
    reporter = Reporter(output_dir=output_dir)
    filepath = reporter.generate_report(report)
    
    assert os.path.exists(filepath)
    with open(filepath, 'r') as f:
        data = json.load(f)
        assert data["total_tests"] == 1
        assert data["passed"] == 1
