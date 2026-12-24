import httpx
import pytest

from app.services import llm_client as module


class _Response:
    def __init__(self, status, body=None):
        self.status_code, self._body, self.text = status, body, "error"

    def json(self):
        return self._body


def _setup(monkeypatch, responses):
    calls = []
    monkeypatch.setattr(module.settings, "gemini_api_key", "test-key")
    monkeypatch.setattr(module.time, "sleep", lambda s: None)

    def fake_post(url, **kwargs):
        calls.append(url)
        return responses[len(calls) - 1]

    monkeypatch.setattr(httpx, "post", fake_post)
    return calls


def test_retries_503_then_succeeds(monkeypatch):
    ok = {"candidates": [{"content": {"parts": [{"text": "hello"}]}}]}
    calls = _setup(monkeypatch, [_Response(503), _Response(200, ok)])
    assert module.llm_client.chat("s", "u") == "hello"
    assert len(calls) == 2
    assert "test-key" not in calls[0]


def test_bad_key_is_not_retried(monkeypatch):
    calls = _setup(monkeypatch, [_Response(400)])
    with pytest.raises(module.LLMUnavailableError):
        module.llm_client.chat("s", "u")
    assert len(calls) == 1
