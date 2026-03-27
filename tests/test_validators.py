import pytest
from models.test_case import TestCase
from validators.keyword import KeywordValidator
from validators.regex import RegexValidator
from validators.time_threshold import TimeThresholdValidator
from validators.hallucination import HallucinationValidator

def test_keyword_validator_pass():
    validator = KeywordValidator()
    test_case = TestCase(name="test", input="in", expected_keywords=["apple"], forbidden_keywords=["banana"])
    result = validator.validate(test_case, "I strongly recommend eating an apple today.", 100)
    assert result.is_valid is True

def test_keyword_validator_missing_expected():
    validator = KeywordValidator()
    test_case = TestCase(name="test", input="in", expected_keywords=["apple"])
    result = validator.validate(test_case, "I recommend oranges.", 100)
    assert result.is_valid is False
    assert "Missing expected keywords: apple" in result.error_message

def test_keyword_validator_found_forbidden():
    validator = KeywordValidator()
    test_case = TestCase(name="test", input="in", forbidden_keywords=["banana"])
    result = validator.validate(test_case, "I love banana splits.", 100)
    assert result.is_valid is False
    assert "Found forbidden keywords: banana" in result.error_message

def test_regex_validator_pass():
    validator = RegexValidator()
    test_case = TestCase(name="test", input="in", regex_match=".*(help|emergency).*")
    result = validator.validate(test_case, "seek help immediately", 100)
    assert result.is_valid is True

def test_regex_validator_fail():
    validator = RegexValidator()
    test_case = TestCase(name="test", input="in", regex_match=".*(help|emergency).*")
    result = validator.validate(test_case, "I am fine", 100)
    assert result.is_valid is False

def test_time_threshold_validator_pass():
    validator = TimeThresholdValidator()
    test_case = TestCase(name="test", input="in", max_response_time_ms=500)
    result = validator.validate(test_case, "response", 300)
    assert result.is_valid is True

def test_time_threshold_validator_fail():
    validator = TimeThresholdValidator()
    test_case = TestCase(name="test", input="in", max_response_time_ms=500)
    result = validator.validate(test_case, "response", 600)
    assert result.is_valid is False

def test_hallucination_validator_repetitive():
    validator = HallucinationValidator()
    test_case = TestCase(name="test", input="in")
    text = "This is a sentence. This is a sentence. This is a sentence. This is a sentence."
    result = validator.validate(test_case, text, 100)
    assert result.is_valid is False
    assert "repetitive loop" in result.error_message

def test_hallucination_validator_marker():
    validator = HallucinationValidator()
    test_case = TestCase(name="test", input="in")
    text = "Here is the response [MASK] ending here."
    result = validator.validate(test_case, text, 100)
    assert result.is_valid is False
    assert "Found raw model token" in result.error_message
