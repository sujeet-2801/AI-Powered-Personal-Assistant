"""Context and conversation management for Jarvis."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Optional
from collections import deque

CONTEXT_DIR = Path(__file__).parent.parent / "data"
CONTEXT_FILE = CONTEXT_DIR / "conversation_context.json"


class ConversationContext:
    """Manages conversation context and history for realistic responses."""
    
    def __init__(self, max_history: int = 10):
        """Initialize conversation context manager."""
        self.max_history = max_history
        self.messages = deque(maxlen=max_history)
        self.user_info = {}
        self.topic_stack = []
        self.last_topics = deque(maxlen=3)
        self._load_history()
    
    def add_message(self, role: str, content: str, timestamp: Optional[datetime] = None) -> None:
        """Add a message to conversation history."""
        msg = {
            "role": role,
            "content": content,
            "timestamp": (timestamp or datetime.now()).isoformat()
        }
        self.messages.append(msg)
    
    def add_user_info(self, key: str, value: str) -> None:
        """Store user information for context."""
        self.user_info[key] = value
    
    def get_user_info(self, key: str) -> Optional[str]:
        """Retrieve stored user information."""
        return self.user_info.get(key)
    
    def push_topic(self, topic: str) -> None:
        """Push a topic onto the stack for multi-topic conversations."""
        self.topic_stack.append(topic)
        self.last_topics.append(topic)
    
    def pop_topic(self) -> Optional[str]:
        """Pop the current topic from the stack."""
        if self.topic_stack:
            return self.topic_stack.pop()
        return None
    
    def current_topic(self) -> Optional[str]:
        """Get the current topic."""
        return self.topic_stack[-1] if self.topic_stack else None
    
    def get_context_summary(self, last_n: int = 5) -> str:
        """Get a summary of recent context for AI prompts."""
        if not self.messages:
            return "No prior conversation history."
        
        recent = list(self.messages)[-last_n:]
        summary = "Recent conversation:\n"
        for msg in recent:
            summary += f"{msg['role'].upper()}: {msg['content']}\n"
        return summary
    
    def get_context_aware_prompt(self, user_prompt: str) -> str:
        """Build a context-aware prompt for the AI."""
        context_parts = []
        
        # Add user info if available
        if self.user_info:
            context_parts.append("User Context:")
            for key, value in self.user_info.items():
                context_parts.append(f"  - {key}: {value}")
        
        # Add current topic if any
        if self.current_topic():
            context_parts.append(f"\nCurrent Topic: {self.current_topic()}")
        
        # Add conversation history
        if self.messages:
            context_parts.append("\nRecent Context:")
            context_parts.append(self.get_context_summary(3))
        
        # Add the actual prompt
        context_parts.append(f"\nUser Query: {user_prompt}")
        
        return "\n".join(context_parts)
    
    def clear_history(self) -> None:
        """Clear conversation history."""
        self.messages.clear()
    
    def clear_all(self) -> None:
        """Clear all context and history."""
        self.messages.clear()
        self.user_info.clear()
        self.topic_stack.clear()
        self.last_topics.clear()
    
    def save_history(self) -> bool:
        """Save conversation history to file."""
        try:
            CONTEXT_DIR.mkdir(parents=True, exist_ok=True)
            data = {
                "messages": list(self.messages),
                "user_info": self.user_info,
                "topic_stack": self.topic_stack,
                "last_topics": list(self.last_topics),
            }
            with open(CONTEXT_FILE, 'w') as f:
                json.dump(data, f, indent=2)
            return True
        except Exception:
            return False
    
    def _load_history(self) -> None:
        """Load conversation history from file."""
        if not CONTEXT_FILE.exists():
            return
        
        try:
            with open(CONTEXT_FILE, 'r') as f:
                data = json.load(f)
            
            for msg in data.get("messages", []):
                self.messages.append(msg)
            
            self.user_info = data.get("user_info", {})
            self.topic_stack = data.get("topic_stack", [])
            self.last_topics = deque(data.get("last_topics", []), maxlen=3)
        except Exception:
            pass  # Silently fail to load old history


class ContextAwareResponse:
    """Generates context-aware responses based on conversation history."""
    
    def __init__(self, context: ConversationContext):
        """Initialize response generator."""
        self.context = context
    
    def generate_followup(self, base_response: str) -> str:
        """Generate a follow-up suggestion based on context."""
        current_topic = self.context.current_topic()
        if current_topic:
            return f"\n\nWould you like to know more about {current_topic}?"
        return ""
    
    def personalize_response(self, response: str, user_name: str = "User") -> str:
        """Personalize response with user's name."""
        if user_name and user_name != "User":
            return response.replace("You", user_name).replace("you", user_name.lower())
        return response
