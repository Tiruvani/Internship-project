"""
schemas.py
==========
Pydantic models shared across the whole backend.

Why this file exists:
Every service (event_analyzer, topic_generator, fact_checker, loggers) and
every router needs to agree on the *shape* of data being passed around.
Defining that shape once, here, means:
  - FastAPI can auto-validate incoming requests (bad input -> automatic 422 error)
  - We get auto-generated interactive docs at /docs
  - We avoid passing loose dicts between functions, which is error-prone
  - Every other file just does `from app.models.schemas import X`

Naming convention used below:
  <Thing>Request  -> what the API endpoint receives from the client
  <Thing>Response -> what the API endpoint sends back
  <Thing>Entry    -> what gets saved to history.json / feedback.json
"""

from typing import List, Optional
from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# 1. Event Analysis  (POST /analyze-event)
# ---------------------------------------------------------------------------

class EventAnalysisRequest(BaseModel):
    """Input for analyzing an event description with DistilBERT zero-shot classification."""

    event_description: str = Field(
        ...,
        min_length=10,
        description="Free-text description of the networking event, e.g. 'A fintech founders meetup focused on AI and payments.'",
    )


class EventAnalysisResponse(BaseModel):
    """Output of event analysis: the top themes detected in the event description."""

    themes: List[str] = Field(
        ...,
        description="Top themes extracted from the event description (usually top 3).",
    )


# ---------------------------------------------------------------------------
# 2. Conversation Generation  (POST /generate-conversation)
# ---------------------------------------------------------------------------

class ConversationRequest(BaseModel):
    """Input for generating personalized conversation starters with GPT-2."""

    bio: str = Field(
        ...,
        min_length=5,
        description="The user's short professional bio.",
    )
    interests: List[str] = Field(
        ...,
        min_length=1,
        description="List of the user's personal/professional interests.",
    )
    themes: List[str] = Field(
        ...,
        min_length=1,
        description="Event themes, typically the output of /analyze-event.",
    )


class ConversationResponse(BaseModel):
    """Output of conversation generation: the candidate conversation starters."""

    starters: List[str] = Field(
        ...,
        description="Generated conversation starter suggestions (usually 3).",
    )


# ---------------------------------------------------------------------------
# 3. Fact Checking  (POST /fact-check)
# ---------------------------------------------------------------------------

class FactCheckRequest(BaseModel):
    """Input for verifying a claim or topic against Wikipedia."""

    query: str = Field(
        ...,
        min_length=2,
        description="The term or claim to verify, e.g. a company name or topic mentioned in a starter.",
    )


class FactCheckResponse(BaseModel):
    """Output of the Wikipedia fact-check."""

    verification_status: str = Field(
        ...,
        description="One of: 'verified', 'not_found', 'error'.",
    )
    summary: Optional[str] = Field(
        default=None,
        description="Short Wikipedia summary of the topic, if found.",
    )
    source_url: Optional[str] = Field(
        default=None,
        description="Link to the Wikipedia page used for verification, if found.",
    )


# ---------------------------------------------------------------------------
# 4. Persistence entries  (used by history_logger.py / feedback_logger.py)
# ---------------------------------------------------------------------------

class HistoryEntry(BaseModel):
    """A single saved record of a networking session, written to history.json."""

    session_id: str = Field(..., description="Unique ID for this session.")
    bio: str
    interests: List[str]
    event_description: str
    themes: List[str]
    starters: List[str]
    timestamp: str = Field(..., description="ISO 8601 timestamp of when this session was created.")


class FeedbackEntry(BaseModel):
    """A single like/dislike record for a generated starter, written to feedback.json."""

    session_id: str = Field(..., description="ID of the session this feedback relates to.")
    starter_text: str = Field(..., description="The exact conversation starter being rated.")
    feedback: str = Field(..., description="Either 'like' or 'dislike'.")
    timestamp: str = Field(..., description="ISO 8601 timestamp of when the feedback was given.")


# ---------------------------------------------------------------------------
# 5. Router-only request schemas (save-session, feedback)
# ---------------------------------------------------------------------------
# These don't have a dedicated "service" behind them the way the AI models
# do -- they're thin pass-throughs to history_logger/feedback_logger, so we
# define their request shape here rather than in a separate services file.

class SaveSessionRequest(BaseModel):
    """Input for saving a completed session to history."""

    bio: str
    interests: List[str]
    event_description: str
    themes: List[str]
    starters: List[str]


class FeedbackRequest(BaseModel):
    """Input for submitting like/dislike feedback on a generated starter."""

    session_id: str = Field(..., description="ID of the session this starter belongs to.")
    starter_text: str = Field(..., description="The exact starter being rated.")
    feedback: str = Field(..., description="Either 'like' or 'dislike'.")