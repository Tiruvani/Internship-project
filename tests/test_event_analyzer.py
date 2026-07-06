"""
test_event_analyzer.py
=======================
Unit tests for app/services/event_analyzer.py.

We mock _get_classifier() so these tests run in milliseconds with zero
network access and no real model download -- we're testing OUR logic
(picking the top N themes from a scored list), not DistilBERT itself.
"""

from app.services import event_analyzer


class FakeClassifier:
    """
    A stand-in for the real zero-shot classification pipeline.

    The real pipeline returns a dict with "labels" already sorted by
    confidence (highest first). This fake reproduces that exact shape so
    analyze_event() can't tell the difference.
    """

    def __call__(self, text: str, candidate_labels: list[str]) -> dict:
        return {
            "labels": ["Artificial Intelligence", "Finance & Investing", "Career Growth", "Marketing & Branding"],
            "scores": [0.9, 0.7, 0.5, 0.3],
        }


def test_analyze_event_returns_top_3_themes_by_default(monkeypatch):
    """analyze_event() should return exactly the top 3 labels, in order."""
    monkeypatch.setattr(event_analyzer, "_get_classifier", lambda: FakeClassifier())

    result = event_analyzer.analyze_event("A fintech meetup about AI and payments.")

    assert result.themes == ["Artificial Intelligence", "Finance & Investing", "Career Growth"]


def test_analyze_event_respects_custom_top_n(monkeypatch):
    """analyze_event() should return top_n themes when a non-default value is passed."""
    monkeypatch.setattr(event_analyzer, "_get_classifier", lambda: FakeClassifier())

    result = event_analyzer.analyze_event("Some event description.", top_n=2)

    assert result.themes == ["Artificial Intelligence", "Finance & Investing"]
    assert len(result.themes) == 2
