from typing import List
from dataclasses import dataclass, field
from enum import Enum

class TestStatus(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"

@dataclass
class TestResult:
    test_name: str
    status: TestStatus
    response_time_ms: int
    llm_response: str
    validation_errors: List[str] = field(default_factory=list)

@dataclass
class TestReport:
    total_tests: int
    passed: int
    failed: int
    results: List[TestResult]
    summary: str
