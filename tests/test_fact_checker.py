"""
test_fact_checker.py
======================
Unit tests for app/services/fact_checker.py.

We mock requests.get() to simulate all 3 possible outcomes (verified,
not_found, error) without making any real network calls to Wikipedia.
"""

import requests

from app.services import fact_checker


class FakeResponse:
    """A minimal stand-in for requests.Response, just the parts we use."""

    def __init__(self, status_code: int, json_data: dict | None = None):
        self.status_code = status_code
        self._json_data = json_data or {}

    def json(self) -> dict:
        return self._json_data


def test_fact_check_verified(monkeypatch):
    """A successful Wikipedia lookup should return status='verified' with summary and URL."""
    fake_response = FakeResponse(
        status_code=200,
        json_data={
            "extract": "OpenAI is an AI research organization.",
            "content_urls": {"desktop": {"page": "https://en.wikipedia.org/wiki/OpenAI"}},
        },
    )
    monkeypatch.setattr(fact_checker.requests, "get", lambda *a, **k: fake_response)

    result = fact_checker.fact_check("OpenAI")

    assert result.verification_status == "verified"
    assert result.summary == "OpenAI is an AI research organization."
    assert result.source_url == "https://en.wikipedia.org/wiki/OpenAI"


def test_fact_check_not_found_on_404(monkeypatch):
    """A 404 from Wikipedia should return status='not_found'."""
    fake_response = FakeResponse(status_code=404)
    monkeypatch.setattr(fact_checker.requests, "get", lambda *a, **k: fake_response)

    result = fact_checker.fact_check("asdkfjaslkdjflaksjdf")

    assert result.verification_status == "not_found"
    assert result.summary is None


def test_fact_check_not_found_when_no_extract(monkeypatch):
    """A 200 response with no usable 'extract' field (e.g. disambiguation page) is treated as not_found."""
    fake_response = FakeResponse(status_code=200, json_data={"content_urls": {}})
    monkeypatch.setattr(fact_checker.requests, "get", lambda *a, **k: fake_response)

    result = fact_checker.fact_check("Mercury")

    assert result.verification_status == "not_found"


def test_fact_check_error_on_network_failure(monkeypatch):
    """A network-level failure (timeout, DNS error, etc.) should return status='error', not crash."""
    def raise_connection_error(*args, **kwargs):
        raise requests.ConnectionError("simulated network failure")

    monkeypatch.setattr(fact_checker.requests, "get", raise_connection_error)

    result = fact_checker.fact_check("anything")

    assert result.verification_status == "error"
    assert result.summary is None


def test_fact_check_error_on_server_error(monkeypatch):
    """A 500-level response from Wikipedia should also return status='error'."""
    fake_response = FakeResponse(status_code=500)
    monkeypatch.setattr(fact_checker.requests, "get", lambda *a, **k: fake_response)

    result = fact_checker.fact_check("anything")

    assert result.verification_status == "error"
