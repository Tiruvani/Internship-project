"""
topic_generator.py
===================
Service responsible for generating personalized networking conversation
starters using GPT-2 Small.

Unlike event_analyzer.py (which classifies text into fixed labels), this
service GENERATES new text. GPT-2 works by predicting the most likely next
word, given everything before it. So instead of "picking from options," our
job here is to write a good PROMPT that naturally continues into a useful
conversation starter -- this technique is called "prompt engineering."
"""

from functools import lru_cache
from transformers import pipeline

from app.models.schemas import ConversationResponse

MODEL_NAME = "gpt2"
MAX_NEW_TOKENS = 50
NUM_STARTERS = 3


@lru_cache(maxsize=1)
def _get_generator():
    """Load and cache the GPT-2 text-generation pipeline."""
    return pipeline(task="text-generation", model=MODEL_NAME)


def _build_prompt(bio: str, interests: list[str], themes: list[str]) -> str:
    """
    Construct the text prompt that GPT-2 will continue.

    This uses FEW-SHOT PROMPTING: we show the model 2 example conversation
    starters first, so it has a concrete pattern to imitate. Without this,
    GPT-2 Small (trained on raw, unfiltered internet text) tends to drift
    into unrelated web-boilerplate patterns -- e.g. URLs or link lists --
    because it has no concrete idea what "a conversation starter" should
    look like from the instruction alone.
    """
    interests_text = ", ".join(interests)
    themes_text = ", ".join(themes)

    examples = (
        "Bio: Product manager passionate about sustainability.\n"
        "Interests: hiking, climate policy\n"
        "Event themes: Sustainability & Climate, Startups & Entrepreneurship\n"
        "Conversation starter: \"I'd love to hear how you think startups can "
        "make climate action more scalable.\"\n"
        "\n"
        "Bio: Marketing lead with a background in data analytics.\n"
        "Interests: data visualization, running\n"
        "Event themes: Marketing & Branding, Software Engineering\n"
        "Conversation starter: \"What's the most creative use of data you've "
        "seen in a marketing campaign recently?\"\n"
        "\n"
    )

    new_case = (
        f"Bio: {bio}\n"
        f"Interests: {interests_text}\n"
        f"Event themes: {themes_text}\n"
        f"Conversation starter: \""
    )

    return examples + new_case


def _clean_starter(raw_text: str, prompt: str) -> str:
    """
    Post-process raw GPT-2 output into a presentable single-sentence starter.

    Steps:
    1. Remove the echoed prompt.
    2. Cut off at the first line break.
    3. Since our prompt ends by opening a quote, prefer cutting at the
       closing quote for a clean, complete phrase. Fall back to
       sentence-ending punctuation, then to the raw completion if neither
       is found -- we never silently drop a result.
    4. Strip leading/trailing whitespace and any stray quote characters.
    """
    completion = raw_text[len(prompt):]
    completion = completion.split("\n")[0]

    if '"' in completion:
        completion = completion.split('"')[0]
    else:
        for end_char in [".", "?", "!"]:
            if end_char in completion:
                completion = completion.split(end_char)[0] + end_char
                break

    return completion.strip().strip('"')


def generate_conversation_starters(
    bio: str,
    interests: list[str],
    themes: list[str],
) -> ConversationResponse:
    """Generate personalized conversation starters for a networking event."""
    generator = _get_generator()
    prompt = _build_prompt(bio, interests, themes)

    raw_outputs = generator(
        prompt,
        max_new_tokens=MAX_NEW_TOKENS,
        num_return_sequences=NUM_STARTERS,
        do_sample=True,
        top_k=50,
        temperature=0.9,
        repetition_penalty=1.3,
        no_repeat_ngram_size=2,
        pad_token_id=generator.tokenizer.eos_token_id,
    )

    starters = [_clean_starter(item["generated_text"], prompt) for item in raw_outputs]
    starters = [s for s in starters if s]

    return ConversationResponse(starters=starters)