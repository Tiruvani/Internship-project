"""
main.py
=======
Entry point for the FastAPI backend.
"""

from fastapi import FastAPI

from app.routers import conversation

app = FastAPI(
    title="Personalized Networking Assistant",
    description="Generates personalized conversation starters for networking events.",
    version="0.1.0",
)

app.include_router(conversation.router)


@app.get("/")
def read_root() -> dict:
    """Root health-check endpoint."""
    return {"status": "ok", "service": "Personalized Networking Assistant API"}