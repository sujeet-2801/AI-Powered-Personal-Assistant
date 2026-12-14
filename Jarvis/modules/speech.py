import os

try:
    import speech_recognition as sr
except ModuleNotFoundError:
    sr = None

try:
    import pyttsx3
except ModuleNotFoundError:
    pyttsx3 = None


class SpeechManager:
    def __init__(self):
        self.engine = None
        self.recognizer = None
        self._init_tts()
        self._init_stt()

    def _init_tts(self):
        if pyttsx3 is None:
            print("WARNING: pyttsx3 is unavailable. Text-to-speech will be disabled.")
            return
        try:
            self.engine = pyttsx3.init()
            self.engine.setProperty("rate", 170)
            self.engine.setProperty("volume", 1.0)
            voices = self.engine.getProperty("voices")
            if voices:
                self.engine.setProperty("voice", voices[0].id)
        except Exception as exc:
            print(f"⚠️ TTS unavailable: {exc}")

    def _init_stt(self):
        if sr is None:
            print("WARNING: SpeechRecognition is unavailable. Voice input will be disabled.")
            return
        try:
            self.recognizer = sr.Recognizer()
            self.recognizer.energy_threshold = 300
            self.recognizer.dynamic_energy_threshold = True
        except Exception as exc:
            print(f"⚠️ STT unavailable: {exc}")

    def speak(self, text):
        if self.engine is None:
            print(f"JARVIS: {text}")
            return
        try:
            self.engine.say(text)
            self.engine.runAndWait()
        except Exception as exc:
            print(f"⚠️ TTS error: {exc}")

    def listen(self):
        if self.recognizer is None or sr is None:
            print("⚠️ Voice input disabled. Install SpeechRecognition to enable microphone listening.")
            return ""
        try:
            with sr.Microphone() as source:
                print("\n🎤 Listening...")
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                audio = self.recognizer.listen(source, timeout=8, phrase_time_limit=8)
                command = self.recognizer.recognize_google(audio)
                print("You:", command)
                return command.lower()
        except sr.WaitTimeoutError:
            print("⌛ No speech detected.")
        except sr.UnknownValueError:
            print("❌ Could not understand.")
        except sr.RequestError:
            print("Speech recognition service is unavailable.")
        except Exception as exc:
            print(f"Microphone error: {exc}")
        return ""
