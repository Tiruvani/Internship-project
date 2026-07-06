"""
feedback_logger.py
===================
Service responsible for saving and retrieving user feedback (like/dislike)
on generated conversation starters, persisted to feedback.json.
"""

import json
from datetime import datetime, timezone
from pathlib import Path

from app.models.schemas import FeedbackEntry

FEEDBACK_FILE_PATH = Path(__file__).resolve().parent.parent.parent / "feedback.json"
VALID_FEEDBACK_VALUES = {"like", "dislike"}


def _load_raw_feedback() -> list[dict]:
    """Load the raw list of feedback records from disk."""
    if not FEEDBACK_FILE_PATH.exists():
        return []
    try:
        with open(FEEDBACK_FILE_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError):
        return []
    if not isinstance(data, list):
        return []
    return data


def _save_raw_feedback(records: list[dict]) -> None:
    """Write the full list of feedback records back to disk, pretty-printed."""
    with open(FEEDBACK_FILE_PATH, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2)


def save_feedback(session_id: str, starter_text: str, feedback: str) -> FeedbackEntry:
    """Save a like/dislike rating for a specific generated starter."""
    if feedback not in VALID_FEEDBACK_VALUES:
        raise ValueError(f"feedback must be one of {VALID_FEEDBACK_VALUES}, got '{feedback}'")

    entry = FeedbackEntry(
        session_id=session_id,
        starter_text=starter_text,
        feedback=feedback,
        timestamp=datetime.now(timezone.utc).isoformat(),
    )
    records = _load_raw_feedback()
    records.append(entry.model_dump())
    _save_raw_feedback(records)
    return entry


def get_all_feedback() -> list[FeedbackEntry]:
    """Retrieve all saved feedback records, most recent first."""
    raw_records = _load_raw_feedback()
    entries: list[FeedbackEntry] = []
    for record in raw_records:
        try:
            entries.append(FeedbackEntry(**record))
        except Exception:
            continue
    entries.sort(key=lambda e: e.timestamp, reverse=True)
    return entries