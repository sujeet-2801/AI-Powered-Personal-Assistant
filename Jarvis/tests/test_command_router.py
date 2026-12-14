import unittest
from unittest.mock import MagicMock, patch

import speech_recognition as sr

from modules.command_router import route
from voice.speech_to_text import SpeechToText


class CommandRouterTests(unittest.TestCase):
    @patch("modules.command_router.screenshot_manager.handle", return_value="Screenshot captured successfully.")
    def test_screenshot_is_routed_before_fallback(self, _handler):
        self.assertEqual(route("take a screenshot"), "Screenshot captured successfully.")

    def test_unknown_command_can_reach_gemini(self):
        self.assertIsNone(route("explain quantum entanglement"))

    def test_listen_does_not_prompt_when_voice_is_unrecognized(self):
        stt = SpeechToText()
        stt.recognizer = MagicMock()
        stt.recognizer.listen.side_effect = sr.WaitTimeoutError()

        with patch("builtins.input") as mock_input:
            self.assertEqual(stt.listen(), "")
            mock_input.assert_not_called()
