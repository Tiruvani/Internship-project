"""
conversation.py
================
FastAPI router exposing the core application flow as HTTP endpoints.
"""

from fastapi import APIRouter, HTTPException

from app.models.schemas import (
    EventAnalysisRequest, EventAnalysisResponse,
    ConversationRequest, ConversationResponse,
    FactCheckRequest, FactCheckResponse,
    SaveSessionRequest, FeedbackRequest,
    HistoryEntry, FeedbackEntry,
)
from app.services.event_analyzer import analyze_event
from app.services.topic_generator import generate_conversation_starters
from app.services.fact_checker import fact_check
from app.services.history_logger import save_session, get_all_history
from app.services.feedback_logger import save_feedback, get_all_feedback

router = APIRouter()


@router.post("/analyze-event", response_model=EventAnalysisResponse)
def analyze_event_route(request: EventAnalysisRequest) -> EventAnalysisResponse:
    return analyze_event(request.event_description)


@router.post("/generate-conversation", response_model=ConversationResponse)
def generate_conversation_route(request: ConversationRequest) -> ConversationResponse:
    return generate_conversation_starters(
        bio=request.bio, interests=request.interests, themes=request.themes,
    )


@router.post("/fact-check", response_model=FactCheckResponse)
def fact_check_route(request: FactCheckRequest) -> FactCheckResponse:
    return fact_check(request.query)


@router.post("/save-session", response_model=HistoryEntry)
def save_session_route(request: SaveSessionRequest) -> HistoryEntry:
    return save_session(
        bio=request.bio, interests=request.interests,
        event_description=request.event_description,
        themes=request.themes, starters=request.starters,
    )


@router.post("/feedback", response_model=FeedbackEntry)
def submit_feedback_route(request: FeedbackRequest) -> FeedbackEntry:
    try:
        return save_feedback(
            session_id=request.session_id,
            starter_text=request.starter_text,
            feedback=request.feedback,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/history", response_model=list[HistoryEntry])
def get_history_route() -> list[HistoryEntry]:
    return get_all_history()


@router.get("/feedback-history", response_model=list[FeedbackEntry])
def get_feedback_history_route() -> list[FeedbackEntry]:
    return get_all_feedback()