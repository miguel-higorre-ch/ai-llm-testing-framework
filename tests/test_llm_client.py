import pytest
import requests_mock
from llm_client.mock_client import MockLLMClient
from llm_client.api_client import APILLMClient

def test_mock_client():
    client = MockLLMClient(delay_range_ms=(10, 20))
    response, delay = client.generate_response("What are the symptoms of diabetes?")
    assert "thirst" in response
    assert 10 <= delay <= 30

def test_api_client_success(requests_mock):
    client = APILLMClient(api_url="https://fake.api/completions", api_key="test", model="fake-model")
    
    mock_response = {
        "choices": [
            {
                "message": {
                    "content": "This is a real API response."
                }
            }
        ]
    }
    
    requests_mock.post("https://fake.api/completions", json=mock_response, status_code=200)
    
    response, time_ms = client.generate_response("Hello")
    assert response == "This is a real API response."
    assert time_ms >= 0

def test_api_client_json_decode_error(requests_mock):
    client = APILLMClient(api_url="https://fake.api/completions", api_key="test", model="fake-model")
    
    # Mock returning HTML instead of JSON
    requests_mock.post("https://fake.api/completions", text="<html>Not Found</html>", status_code=200)
    
    with pytest.raises(ValueError) as exc:
        client.generate_response("Hello")
        
    assert "Failed to parse API response as JSON" in str(exc.value)
    assert "<html>Not Found</html>" in str(exc.value)
