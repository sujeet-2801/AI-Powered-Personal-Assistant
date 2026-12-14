import unittest

from modules.conversation import respond


class ConversationTests(unittest.TestCase):
    def test_greeting_has_a_local_spoken_reply(self):
        self.assertEqual(respond("hello jarvis"), "Hello. How can I help you today?")

    def test_open_ended_question_falls_through_to_ai(self):
        self.assertIsNone(respond("explain quantum computing"))
