"""
test_topic_generator.py
=========================
Unit tests for app/services/topic_generator.py.

Same mocking philosophy as test_event_analyzer.py: we replace _get_generator()
with a fake that returns fixed GPT-2-style output, so we can test our prompt
construction and cleanup logic without ever loading the real GPT-2 model.
"""

from types import SimpleNamespace

from app.services import topic_generator


class FakeGenerator:
    """
    A stand-in for the real GPT-2 text-generation pipeline.

    Mimics the real pipeline's call signature and return shape: a list of
    dicts, each with a "generated_text" key containing PROMPT + completion
    concatenated together (this is genuinely how the real pipeline behaves).
    """

    # The real pipeline exposes .tokenizer.eos_token_id, which our code reads
    # when building the `pad_token_id` argument -- so the fake needs it too.
    tokenizer = SimpleNamespace(eos_token_id=0)

    def __call__(self, prompt: str, **kwargs) -> list[dict]:
        num_sequences = kwargs.get("num_return_sequences", 1)
        fake_completion = "This is a fake conversation starter.\""
        return [{"generated_text": prompt + fake_completion} for _ in range(num_sequences)]


def test_generate_conversation_starters_returns_requested_count(monkeypatch):
    """generate_conversation_starters() should return NUM_STARTERS starters."""
    monkeypatch.setattr(topic_generator, "_get_generator", lambda: FakeGenerator())

    result = topic_generator.generate_conversation_starters(
        bio="Software engineer interested in AI.",
        interests=["chess"],
        themes=["Artificial Intelligence"],
    )

    assert len(result.starters) == topic_generator.NUM_STARTERS


def test_generate_conversation_starters_cleans_output(monkeypatch):
    """Generated starters should have the prompt stripped and be clean text."""
    monkeypatch.setattr(topic_generator, "_get_generator", lambda: FakeGenerator())

    result = topic_generator.generate_conversation_starters(
        bio="Test bio", interests=["x"], themes=["y"],
    )

    for starter in result.starters:
        assert starter == "This is a fake conversation starter."
        assert "Bio:" not in starter  # prompt should never leak into the output


def test_clean_starter_cuts_at_closing_quote():
    """_clean_starter() should stop at the first closing quote."""
    prompt = "Conversation starter: \""
    raw = prompt + "What got you into this field?\" trailing junk after"

    cleaned = topic_generator._clean_starter(raw, prompt)

    assert cleaned == "What got you into this field?"


def test_clean_starter_falls_back_to_raw_text_when_no_punctuation():
    """
    If GPT-2 produces no closing quote or sentence-ending punctuation,
    _clean_starter() should keep the raw completion rather than discarding
    it -- this was a real bug we hit and fixed during manual testing.
    """
    prompt = "Conversation starter: \""
    raw = prompt + "some incomplete trailing thought without punctuation"

    cleaned = topic_generator._clean_starter(raw, prompt)

    assert cleaned == "some incomplete trailing thought without punctuation"
    assert cleaned != ""
