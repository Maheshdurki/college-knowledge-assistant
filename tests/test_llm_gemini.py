"""
Unit and live integration tests for Google Gemini LLM integration.
Verifies strict error handling (no silent fallback to MockLLM), timeout clamping,
provider validation, and live connectivity when GEMINI_API_KEY is configured.
"""
from types import SimpleNamespace
import pytest

from src.config import settings
from src.llm import GeminiLLM, LLMServiceError, MockLLM, get_llm


def test_gemini_missing_key_raises_without_mock_fallback():
    llm = GeminiLLM(api_key="", model_name="gemini-3.5-flash")
    assert llm.is_configured() is False
    with pytest.raises(LLMServiceError) as exc_info:
        llm.generate("What is the attendance rule?")
    assert exc_info.value.status_code == 503
    assert exc_info.value.error_code == "missing_api_key"


def test_gemini_placeholder_key_rejected():
    llm = GeminiLLM(api_key="your_gemini_api_key_here", model_name="gemini-3.5-flash")
    assert llm.is_configured() is False
    with pytest.raises(LLMServiceError) as exc_info:
        llm.generate("Hello")
    assert exc_info.value.error_code == "missing_api_key"


def test_gemini_timeout_clamped_to_minimum_10s():
    llm = GeminiLLM(api_key="", model_name="gemini-3.5-flash", timeout_ms=2000)
    assert llm.timeout_ms >= 10_000


class FakeAPIError(Exception):
    def __init__(self, code: int, status: str, message: str = ""):
        super().__init__(message or status)
        self.code = code
        self.status = status


@pytest.mark.parametrize(
    "exc, expected_status, expected_code",
    [
        (FakeAPIError(401, "UNAUTHENTICATED"), 502, "auth_error"),
        (FakeAPIError(403, "PERMISSION_DENIED"), 502, "auth_error"),
        (FakeAPIError(429, "RESOURCE_EXHAUSTED"), 429, "quota_exceeded"),
        (FakeAPIError(404, "NOT_FOUND"), 502, "model_unavailable"),
        (FakeAPIError(503, "UNAVAILABLE"), 503, "service_unavailable"),
        (FakeAPIError(504, "DEADLINE_EXCEEDED"), 504, "timeout"),
        (RuntimeError("Request timed out waiting for server"), 504, "timeout"),
    ],
)
def test_gemini_error_mapping_propagates_cleanly(exc, expected_status, expected_code, monkeypatch):
    secret_key = "fake_secret_token_value_12345"
    llm = GeminiLLM(api_key="", model_name="gemini-3.5-flash")
    llm.api_key = secret_key

    class FailingModels:
        def generate_content(self, **kwargs):
            raise exc

    llm._client = SimpleNamespace(models=FailingModels())

    with pytest.raises(LLMServiceError) as exc_info:
        llm.generate("Test prompt")

    assert exc_info.value.status_code == expected_status
    assert exc_info.value.error_code == expected_code
    assert secret_key not in exc_info.value.message


def test_get_llm_provider_selection(monkeypatch):
    monkeypatch.setattr(settings, "LLM_PROVIDER", "mock")
    assert isinstance(get_llm(), MockLLM)

    with pytest.raises(LLMServiceError) as exc_info:
        get_llm("unsupported_provider")
    assert exc_info.value.error_code == "invalid_provider"


@pytest.mark.skipif(
    not settings.GEMINI_API_KEY or settings.GEMINI_API_KEY == "your_gemini_api_key_here",
    reason="Live GEMINI_API_KEY not configured in environment.",
)
def test_gemini_live_connection():
    llm = GeminiLLM(
        api_key=settings.GEMINI_API_KEY,
        model_name=settings.GEMINI_MODEL,
        timeout_ms=settings.GEMINI_TIMEOUT_MS,
    )
    reply = llm.generate("Reply with exactly one word: OK", temperature=0.0)
    assert isinstance(reply, str) and len(reply.strip()) > 0
