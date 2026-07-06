"""
streamlit_app.py
=================
Streamlit frontend for the Personalized Networking Assistant.

This file contains ONLY presentation logic -- it collects user input,
calls the FastAPI backend over HTTP, and displays results. It has no idea
how DistilBERT, GPT-2, or Wikipedia verification actually work internally;
it just talks to the API endpoints we built in app/routers/conversation.py.

Why st.session_state is used throughout:
Streamlit re-runs this entire script top-to-bottom on every user
interaction (every button click, every text change). Local variables would
reset each time, so anything that needs to persist across reruns -- the
generated themes, starters, and the current session_id -- is stored in
st.session_state instead.
"""

import streamlit as st
import requests

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
BACKEND_URL = "http://127.0.0.1:8000"
REQUEST_TIMEOUT_SECONDS = 60  # generous timeout: GPT-2/DistilBERT calls can be slow on CPU


# ---------------------------------------------------------------------------
# Backend call helpers
# ---------------------------------------------------------------------------
# Each function wraps one API call and handles connection errors gracefully,
# so a backend hiccup shows a friendly message instead of crashing the app.

def call_analyze_event(event_description: str) -> list[str] | None:
    """Call POST /analyze-event and return the list of themes, or None on failure."""
    try:
        response = requests.post(
            f"{BACKEND_URL}/analyze-event",
            json={"event_description": event_description},
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        return response.json()["themes"]
    except requests.RequestException as e:
        st.error(f"Could not analyze event: {e}")
        return None


def call_generate_conversation(bio: str, interests: list[str], themes: list[str]) -> list[str] | None:
    """Call POST /generate-conversation and return the list of starters, or None on failure."""
    try:
        response = requests.post(
            f"{BACKEND_URL}/generate-conversation",
            json={"bio": bio, "interests": interests, "themes": themes},
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        return response.json()["starters"]
    except requests.RequestException as e:
        st.error(f"Could not generate conversation starters: {e}")
        return None


def call_fact_check(query: str) -> dict | None:
    """Call POST /fact-check and return the result dict, or None on failure."""
    try:
        response = requests.post(
            f"{BACKEND_URL}/fact-check",
            json={"query": query},
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        st.error(f"Could not fact-check: {e}")
        return None


def call_save_session(bio: str, interests: list[str], event_description: str, themes: list[str], starters: list[str]) -> str | None:
    """Call POST /save-session and return the new session_id, or None on failure."""
    try:
        response = requests.post(
            f"{BACKEND_URL}/save-session",
            json={
                "bio": bio,
                "interests": interests,
                "event_description": event_description,
                "themes": themes,
                "starters": starters,
            },
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        return response.json()["session_id"]
    except requests.RequestException as e:
        st.error(f"Could not save session: {e}")
        return None


def call_submit_feedback(session_id: str, starter_text: str, feedback: str) -> bool:
    """Call POST /feedback. Returns True on success, False on failure."""
    try:
        response = requests.post(
            f"{BACKEND_URL}/feedback",
            json={"session_id": session_id, "starter_text": starter_text, "feedback": feedback},
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        return True
    except requests.RequestException as e:
        st.error(f"Could not save feedback: {e}")
        return False


def call_get_history() -> list[dict]:
    """Call GET /history and return the list of past sessions (empty list on failure)."""
    try:
        response = requests.get(f"{BACKEND_URL}/history", timeout=REQUEST_TIMEOUT_SECONDS)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        st.error(f"Could not load history: {e}")
        return []


def call_get_feedback_history() -> list[dict]:
    """Call GET /feedback-history and return the list of feedback records (empty list on failure)."""
    try:
        response = requests.get(f"{BACKEND_URL}/feedback-history", timeout=REQUEST_TIMEOUT_SECONDS)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        st.error(f"Could not load feedback history: {e}")
        return []


# ---------------------------------------------------------------------------
# Session state initialization
# ---------------------------------------------------------------------------
# These keys persist across Streamlit reruns for the current browser session.
if "themes" not in st.session_state:
    st.session_state.themes = []
if "starters" not in st.session_state:
    st.session_state.starters = []
if "session_id" not in st.session_state:
    st.session_state.session_id = None
if "feedback_given" not in st.session_state:
    # Tracks which starters have already been rated this session, so we can
    # disable buttons after a click instead of allowing duplicate feedback.
    st.session_state.feedback_given = {}


# ---------------------------------------------------------------------------
# Page layout
# ---------------------------------------------------------------------------
st.set_page_config(page_title="Personalized Networking Assistant", page_icon="🤝")
st.title("🤝 Personalized Networking Assistant")
st.caption("Prepare for your next networking event with AI-generated conversation starters.")

tab_main, tab_history, tab_feedback = st.tabs(["Generate", "History", "Feedback History"])

# ---------------------------------------------------------------------------
# TAB 1: Generate
# ---------------------------------------------------------------------------
with tab_main:
    st.subheader("Tell us about you and the event")

    bio = st.text_area("Bio", placeholder="e.g. Software engineer interested in AI and fintech.")
    interests_input = st.text_input("Interests (comma-separated)", placeholder="e.g. rock climbing, chess, sci-fi novels")
    event_description = st.text_area("Event Description", placeholder="e.g. A fintech founders meetup focused on AI and payments.")

    if st.button("Generate", type="primary"):
        if not bio.strip() or not interests_input.strip() or not event_description.strip():
            st.warning("Please fill in Bio, Interests, and Event Description before generating.")
        else:
            interests = [i.strip() for i in interests_input.split(",") if i.strip()]

            with st.spinner("Analyzing event themes..."):
                themes = call_analyze_event(event_description)

            if themes:
                st.session_state.themes = themes

                with st.spinner("Generating personalized conversation starters..."):
                    starters = call_generate_conversation(bio, interests, themes)

                if starters:
                    st.session_state.starters = starters
                    st.session_state.feedback_given = {}

                    # Save this session immediately so its session_id exists
                    # before the user can click Like/Dislike on any starter.
                    session_id = call_save_session(bio, interests, event_description, themes, starters)
                    st.session_state.session_id = session_id

    # Display themes, if we have any generated in this session.
    if st.session_state.themes:
        st.markdown("### 🏷️ Event Themes")
        for theme in st.session_state.themes:
            st.markdown(f"- {theme}")

    # Display starters with Like/Dislike buttons.
    if st.session_state.starters:
        st.markdown("### 💬 Conversation Starters")
        for idx, starter in enumerate(st.session_state.starters):
            st.markdown(f"**{idx + 1}.** {starter}")

            already_rated = st.session_state.feedback_given.get(idx)
            col1, col2, col3 = st.columns([1, 1, 4])

            with col1:
                if st.button("👍 Like", key=f"like_{idx}", disabled=bool(already_rated)):
                    if call_submit_feedback(st.session_state.session_id, starter, "like"):
                        st.session_state.feedback_given[idx] = "like"
                        st.rerun()

            with col2:
                if st.button("👎 Dislike", key=f"dislike_{idx}", disabled=bool(already_rated)):
                    if call_submit_feedback(st.session_state.session_id, starter, "dislike"):
                        st.session_state.feedback_given[idx] = "dislike"
                        st.rerun()

            with col3:
                if already_rated:
                    st.caption(f"You rated this: {already_rated}")

        st.divider()

        # Fact-check section, using any generated starter's topic as reference.
        st.markdown("### 🔍 Fact Check")
        fact_check_query = st.text_input(
            "Verify a topic mentioned in a starter (e.g. a company or technology name)",
            key="fact_check_query",
        )
        if st.button("Fact Check"):
            if not fact_check_query.strip():
                st.warning("Enter a topic to fact-check first.")
            else:
                with st.spinner("Checking Wikipedia..."):
                    result = call_fact_check(fact_check_query)

                if result:
                    status = result["verification_status"]
                    if status == "verified":
                        st.success(f"✅ Verified: {result['summary']}")
                        st.markdown(f"[Source]({result['source_url']})")
                    elif status == "not_found":
                        st.warning("⚠️ No matching Wikipedia entry found for this topic.")
                    else:
                        st.error("❌ Something went wrong while checking this topic. Try again.")


# ---------------------------------------------------------------------------
# TAB 2: History
# ---------------------------------------------------------------------------
with tab_history:
    st.subheader("Previous Sessions")
    if st.button("Refresh History"):
        st.session_state.history_cache = call_get_history()

    history = st.session_state.get("history_cache", call_get_history())

    if not history:
        st.info("No sessions saved yet. Generate some conversation starters first!")
    else:
        for record in history:
            with st.expander(f"{record['event_description'][:60]}... ({record['timestamp'][:19]})"):
                st.markdown(f"**Bio:** {record['bio']}")
                st.markdown(f"**Interests:** {', '.join(record['interests'])}")
                st.markdown(f"**Themes:** {', '.join(record['themes'])}")
                st.markdown("**Starters:**")
                for s in record["starters"]:
                    st.markdown(f"- {s}")


# ---------------------------------------------------------------------------
# TAB 3: Feedback History
# ---------------------------------------------------------------------------
with tab_feedback:
    st.subheader("Previous Feedback")
    if st.button("Refresh Feedback"):
        st.session_state.feedback_cache = call_get_feedback_history()

    feedback_records = st.session_state.get("feedback_cache", call_get_feedback_history())

    if not feedback_records:
        st.info("No feedback submitted yet.")
    else:
        for record in feedback_records:
            icon = "👍" if record["feedback"] == "like" else "👎"
            st.markdown(f"{icon} *\"{record['starter_text']}\"* — {record['timestamp'][:19]}")