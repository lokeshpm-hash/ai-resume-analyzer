from types import SimpleNamespace
from unittest.mock import patch

from app.analyzer import analyze_resume


VALID_JSON = """
{
    "candidate_name": "Test Candidate",
    "score": 85,
    "matched_skills": ["Python", "SQL"],
    "missing_skills": ["FastAPI"],
    "reasoning": "Python and SQL are explicitly present."
}
"""


class FakeModels:
    def __init__(self):
        self.calls = 0

    def count_tokens(self, **kwargs):
        return SimpleNamespace(total_tokens=100)

    def generate_content(self, **kwargs):
        self.calls += 1

        if self.calls == 1:
            return SimpleNamespace(text="invalid json")

        return SimpleNamespace(
            text=VALID_JSON,
            usage_metadata=SimpleNamespace(
                prompt_token_count=100,
                candidates_token_count=50,
                total_token_count=150
            )
        )


class FakeClient:
    def __init__(self, **kwargs):
        self.models = FakeModels()


@patch("app.analyzer.genai.Client", FakeClient)
def test_invalid_json_then_success():
    result, token_usage, cost = analyze_resume(
        "Python SQL",
        "Required: Python, SQL, FastAPI",
        "test-request-123"
    )

    assert result.score == 85
    assert result.matched_skills == ["Python", "SQL"]
    assert token_usage["total_tokens"] == 150
    assert cost >= 0