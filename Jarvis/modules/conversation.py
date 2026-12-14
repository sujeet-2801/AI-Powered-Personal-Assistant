"""Fast, offline conversational responses for Jarvis."""

from __future__ import annotations

from datetime import datetime


def respond(message: str) -> str | None:
    """Return a spoken reply for common conversation, or None for Gemini."""
    message = message.lower().strip().rstrip("?!.")

    if message in {"hello", "hi", "hey", "hello jarvis", "hi jarvis", "hey jarvis"}:
        return "Hello. How can I help you today?"
    if message in {"how are you", "how are you jarvis"}:
        return "I am doing well and ready to help."
    if message in {"good morning", "good morning jarvis"}:
        return "Good morning. What would you like to do?"
    if message in {"good afternoon", "good afternoon jarvis"}:
        return "Good afternoon. How can I help?"
    if message in {"good evening", "good evening jarvis"}:
        return "Good evening. What can I do for you?"
    if message in {"what can you do", "what can you do jarvis"}:
        return (
            "I can have a conversation, answer questions, manage applications, "
            "check network connections, remember information, and help with daily tasks."
        )
    if message in {"who made you", "who created you"}:
        return "I am your Jarvis assistant, configured on this computer."
    if message in {"what time is it", "tell me the time"}:
        return f"It is {datetime.now().strftime('%I:%M %p')}"
    return None
