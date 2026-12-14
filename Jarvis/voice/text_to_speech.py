from __future__ import annotations

import pyttsx3


class TextToSpeech:
    def __init__(self):
        self.engine = pyttsx3.init()

    def speak(self, text: str):
        if not text:
            return
        try:
            self.engine.say(text)
            self.engine.runAndWait()
        except Exception:
            print(text)
