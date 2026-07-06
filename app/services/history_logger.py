"""
history_logger.py
==================
Service responsible for saving and retrieving networking session history,
persisted to history.json.

Design note: we keep this file "boring" on purpose -- its only job is
reading/writing JSON. It knows nothing about DistilBERT, GPT-2, or
Wikipedia. This means if we ever swap history.json for a real database
later, only this file changes; routers and other services stay untouched.
"""

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

from app.models.schemas import HistoryEntry

HISTORY_FILE_PATH = Path(__file__).resolve().parent.parent.parent / "history.json"


def _load_raw_history() -> list[dict]:
    """Load the raw list of history records from disk."""
    if not HISTORY_FILE_PATH.exists():
        return []
    try:
        with open(HISTORY_FILE_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError):
        return []
    if not isinstance(data, list):
        return []
    return data


def _save_raw_history(records: list[dict]) -> None:
    """Write the full list of history records back to disk, pretty-printed."""
    with open(HISTORY_FILE_PATH, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2)


def save_session(
    bio: str,
    interests: list[str],
    event_description: str,
    themes: list[str],
    starters: list[str],
) -> HistoryEntry:
    """Save a completed networking session to history.json."""
    entry = HistoryEntry(
        session_id=str(uuid.uuid4()),
        bio=bio,
        interests=interests,
        event_description=event_description,
        themes=themes,
        starters=starters,
        timestamp=datetime.now(timezone.utc).isoformat(),
    )
    records = _load_raw_history()
    records.append(entry.model_dump())
    _save_raw_history(records)
    return entry


def get_all_history() -> list[HistoryEntry]:
    """Retrieve all saved sessions, most recent first."""
    raw_records = _load_raw_history()
    entries: list[HistoryEntry] = []
    for record in raw_records:
        try:
            entries.append(HistoryEntry(**record))
        except Exception:
            continue
    entries.sort(key=lambda e: e.timestamp, reverse=True)
    return entries