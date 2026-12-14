from __future__ import annotations

import speech_recognition as sr


class SpeechToText:
    def __init__(self):
        self.recognizer = sr.Recognizer()

    def listen(self):
        if not hasattr(sr, "Microphone"):
            return ""
        try:
            with sr.Microphone() as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                audio = self.recognizer.listen(source, timeout=8, phrase_time_limit=8)

            try:
                return self.recognizer.recognize_google(audio)
            except (sr.UnknownValueError, sr.RequestError):
                return ""
        except (sr.WaitTimeoutError, sr.UnknownValueError, sr.RequestError, OSError):
            return ""
        except Exception:
            return ""
