"""
event_analyzer.py
==================
Service responsible for analyzing an event description and extracting its
top themes, using DistilBERT-based zero-shot classification.

Why this file has no HTTP/FastAPI code:
Services are pure business logic. They should work correctly if you import
and call them from a script, a test, or a router -- with zero knowledge of
HTTP requests. This separation is what makes the function easy to unit test
(see tests/test_event_analyzer.py) and easy to reuse (e.g. if we ever add a
CLI or batch-processing mode).
"""

from functools import lru_cache
from transformers import pipeline

from app.models.schemas import EventAnalysisResponse

# ---------------------------------------------------------------------------
# Candidate themes
# ---------------------------------------------------------------------------
# Zero-shot classification needs a list of possible labels to score the text
# against. We define a fixed set of themes relevant to professional
# networking events. This list is easy to extend later (e.g. add "Climate
# Tech" or "Web3") without touching any other code.
CANDIDATE_THEMES: list[str] = [
    "Artificial Intelligence",
    "Startups & Entrepreneurship",
    "Finance & Investing",
    "Healthcare & Biotech",
    "Marketing & Branding",
    "Product Management",
    "Career Growth",
    "Sustainability & Climate",
    "Education & EdTech",
    "Software Engineering",
]


@lru_cache(maxsize=1)
def _get_classifier():
    """
    Load and cache the zero-shot classification pipeline.

    Why @lru_cache: loading a transformer model from disk/HuggingFace Hub
    takes real time (several seconds) and memory. We only want to do this
    ONCE per process, not on every request. lru_cache(maxsize=1) memoizes
    the return value, so the first call loads the model, and every
    subsequent call just reuses the same object instantly.
    """
    return pipeline(
        task="zero-shot-classification",
        model="typeform/distilbert-base-uncased-mnli",
    )


def analyze_event(event_description: str, top_n: int = 3) -> EventAnalysisResponse:
    """
    Analyze an event description and return its top N themes.

    Args:
        event_description: Free-text description of the networking event.
        top_n: How many top themes to return (default 3, per spec).

    Returns:
        EventAnalysisResponse containing the top_n themes, ordered from
        most to least relevant.
    """
    classifier = _get_classifier()

    # The pipeline scores `event_description` against every label in
    # CANDIDATE_THEMES and returns them already sorted by score (highest
    # confidence first) in result["labels"].
    result = classifier(event_description, candidate_labels=CANDIDATE_THEMES)

    top_themes: list[str] = result["labels"][:top_n]

    return EventAnalysisResponse(themes=top_themes)