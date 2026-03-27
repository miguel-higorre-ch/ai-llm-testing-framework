from typing import List, Optional
from dataclasses import dataclass, field

@dataclass
class TestCase:
    name: str
    input: str
    expected_keywords: List[str] = field(default_factory=list)
    forbidden_keywords: List[str] = field(default_factory=list)
    regex_match: Optional[str] = None
    max_response_time_ms: Optional[int] = None
