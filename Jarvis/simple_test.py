import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from main import ask_gemini


class DummyModels:
    class _Models:
        def generate_content(self, **kwargs):
            raise RuntimeError("429 RESOURCE_EXHAUSTED quota exceeded")

    models = _Models()


class DummyClient:
    models = DummyModels.models


def test_fallback_on_quota_error():
    result = ask_gemini("hello", client_instance=DummyClient())
    assert "rate-limited" in result.lower() or "unable to reach" in result.lower()


test_fallback_on_quota_error()
print("fallback test passed")