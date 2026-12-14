import os
import re
import time
from google import genai


class GeminiClient:
    def __init__(self):
        self.client = None
        self._init_client()
        # quota state
        self._quota_blocked = False
        self._quota_unblock_at = 0.0
        self._quota_message = "The AI service is temporarily rate-limited. Please try again in a moment."

    def _init_client(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            print("ERROR: GEMINI_API_KEY not found in .env")
            return
        try:
            self.client = genai.Client(api_key=api_key)
        except Exception as exc:
            print(f"⚠️ Gemini client unavailable: {exc}")

    def _set_quota_block(self, exc_text: str):
        s = exc_text or ""
        # Try to parse a retryDelay like 'retryDelay': '31s' or 'Please retry in 31.39s.'
        m = re.search(r"(retry(?:Delay)?\W*:?\W*)(\d+(?:\.\d+)?)s", s, flags=re.I)
        delay = 60.0
        if m:
            try:
                delay = float(m.group(2))
            except Exception:
                delay = 60.0

        self._quota_blocked = True
        self._quota_unblock_at = time.time() + delay
        self._quota_message = f"The AI service is temporarily rate-limited. Retry after ~{int(delay)}s."

    def ask(self, question):
        # If client missing, return immediate fallback
        if self.client is None:
            return "Sorry, the AI service is currently unavailable."

        # If currently blocked due to quota, check unblock time
        if self._quota_blocked:
            if time.time() < self._quota_unblock_at:
                return self._quota_message
            # unblock expired
            self._quota_blocked = False
            self._quota_unblock_at = 0.0

        models = ["gemini-3.6-flash", "gemini-2.5-flash", "gemini-2.0-flash"]
        last_error = None

        for model in models:
            try:
                print(f"\nTrying {model}...")
                response = self.client.models.generate_content(model=model, contents=question)
                if hasattr(response, "text") and response.text:
                    print(f"✅ Using {model}")
                    return response.text
            except Exception as exc:
                last_error = exc
                txt = str(exc)
                print(f"{model} failed")
                print(txt)
                # If this looks like a quota or rate limit, set a timed block and stop trying
                if ("quota" in txt.lower()) or ("resource_exhausted" in txt.lower()) or ("429" in txt):
                    self._set_quota_block(txt)
                    break
                # For other errors, break to avoid hammering repeatedly
                break

        if self._quota_blocked:
            return self._quota_message

        return "Sorry, the AI service is currently unavailable."
