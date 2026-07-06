"""
test_routes.py
================
Integration tests for the FastAPI routes in app/routers/conversation.py,
using FastAPI's TestClient.

Two things are mocked/isolated here, on purpose:
1. The AI service functions (analyze_event, generate_conversation_starters,
   fact_check) are monkeypatched, same reasoning as the other test files --
   we're testing that the ROUTE correctly calls the service and returns the
   right status code/shape, not re-testing the AI logic itself (that's
   already covered in test_event_analyzer.py / test_topic_generator.py /
   test_fact_checker.py).
2. history.json / feedback.json file paths are redirected to a pytest
   tmp_path (a temporary directory pytest creates and cleans up per test),
   so running tests never touches your real project's history.json or
   feedback.json.
"""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.models.schemas import EventAnalysisResponse, ConversationResponse, FactCheckResponse
from app.routers import conversation
from app.services import history_logger, feedback_logger


@pytest.fixture
def client(tmp_path, monkeypatch):
    """
    Provides a TestClient with history/feedback storage redirected to a
    temporary directory, so tests never write to the real project JSON files.
    """
    monkeypatch.setattr(history_logger, "HISTORY_FILE_PATH", tmp_path / "history.json")
    monkeypatch.setattr(feedback_logger, "FEEDBACK_FILE_PATH", tmp_path / "feedback.json")
    return TestClient(app)


def test_root_health_check(client):
    """GET / should return 200 with a status message."""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_analyze_event_success(client, monkeypatch):
    """POST /analyze-event with valid input should return 200 and themes."""
    monkeypatch.setattr(
        conversation, "analyze_event",
        lambda description: EventAnalysisResponse(themes=["Artificial Intelligence", "Finance & Investing"]),
    )

    response = client.post("/analyze-event", json={"event_description": "A fintech meetup about AI."})

    assert response.status_code == 200
    assert response.json()["themes"] == ["Artificial Intelligence", "Finance & Investing"]


def test_analyze_event_rejects_short_description(client):
    """
    POST /analyze-event with an event_description under 10 characters should
    return 422 -- this confirms Pydantic validation runs BEFORE our route
    code, per EventAnalysisRequest's min_length=10 constraint.
    """
    response = client.post("/analyze-event", json={"event_description": "hi"})
    assert response.status_code == 422


def test_analyze_event_rejects_missing_field(client):
    """POST /analyze-event with no body at all should return 422."""
    response = client.post("/analyze-event", json={})
    assert response.status_code == 422


def test_generate_conversation_success(client, monkeypatch):
    """POST /generate-conversation with valid input should return 200 and starters."""
    monkeypatch.setattr(
        conversation, "generate_conversation_starters",
        lambda bio, interests, themes: ConversationResponse(starters=["Hi there?", "Nice to meet you!"]),
    )

    response = client.post(
        "/generate-conversation",
        json={"bio": "Test bio", "interests": ["ai"], "themes": ["Artificial Intelligence"]},
    )

    assert response.status_code == 200
    assert len(response.json()["starters"]) == 2


def test_generate_conversation_rejects_empty_interests(client):
    """POST /generate-conversation with an empty interests list should return 422."""
    response = client.post(
        "/generate-conversation",
        json={"bio": "Test bio", "interests": [], "themes": ["Artificial Intelligence"]},
    )
    assert response.status_code == 422


def test_fact_check_success(client, monkeypatch):
    """POST /fact-check with valid input should return 200 and a verification result."""
    monkeypatch.setattr(
        conversation, "fact_check",
        lambda query: FactCheckResponse(verification_status="verified", summary="A summary.", source_url="https://en.wikipedia.org/wiki/Test"),
    )

    response = client.post("/fact-check", json={"query": "OpenAI"})

    assert response.status_code == 200
    assert response.json()["verification_status"] == "verified"


def test_save_session_and_get_history(client):
    """
    POST /save-session should return a session with a generated session_id,
    and GET /history should then include it. This exercises the real
    history_logger code (not mocked), using the isolated tmp_path file.
    """
    save_response = client.post(
        "/save-session",
        json={
            "bio": "Test bio",
            "interests": ["ai"],
            "event_description": "Test event",
            "themes": ["Artificial Intelligence"],
            "starters": ["Hi there?"],
        },
    )
    assert save_response.status_code == 200
    session_id = save_response.json()["session_id"]
    assert session_id  # non-empty string

    history_response = client.get("/history")
    assert history_response.status_code == 200
    history = history_response.json()
    assert len(history) == 1
    assert history[0]["session_id"] == session_id


def test_submit_feedback_valid(client):
    """POST /feedback with 'like' or 'dislike' should succeed (200)."""
    save_response = client.post(
        "/save-session",
        json={"bio": "b", "interests": ["x"], "event_description": "e", "themes": ["t"], "starters": ["Hi?"]},
    )
    session_id = save_response.json()["session_id"]

    response = client.post(
        "/feedback",
        json={"session_id": session_id, "starter_text": "Hi?", "feedback": "like"},
    )
    assert response.status_code == 200
    assert response.json()["feedback"] == "like"


def test_submit_feedback_invalid_value_returns_400(client):
    """
    POST /feedback with an invalid feedback value (not 'like'/'dislike')
    should return 400 -- this confirms our router correctly translates the
    service's ValueError into an HTTPException, per app/routers/conversation.py.
    """
    response = client.post(
        "/feedback",
        json={"session_id": "some-id", "starter_text": "Hi?", "feedback": "meh"},
    )
    assert response.status_code == 400
    assert "feedback must be one of" in response.json()["detail"]


def test_get_feedback_history_empty_by_default(client):
    """GET /feedback-history with no feedback submitted yet should return an empty list, not an error."""
    response = client.get("/feedback-history")
    assert response.status_code == 200
    assert response.json() == []
