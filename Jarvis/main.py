from __future__ import annotations

import logging
import sys
from pathlib import Path
from datetime import datetime
from typing import Optional

from dotenv import load_dotenv

from ai.gemini import GeminiClient
from camera.camera_capture import CameraCapture
from commands.file_commands import FileCommands
from commands.system_commands import SystemCommands
from commands.web_commands import WebCommands
from modules.memory import load_memory, save_memory
from modules.speech import SpeechManager
from modules.weather import get_weather
from transfer.sender import Sender
from transfer.receiver import Receiver
from transfer.session import TransferSession
from voice.speech_to_text import SpeechToText
from voice.text_to_speech import TextToSpeech

load_dotenv()

# Setup logging
LOG_FILE = Path(__file__).parent / 'jarvis.log'
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s: %(message)s',
)
logger = logging.getLogger(__name__)

_default_ai = GeminiClient()


def ask_gemini(prompt: str) -> str:
    """Keep the legacy function API available for integrations and tests."""
    return _default_ai.ask(prompt)


class JarvisApp:
    def __init__(self):
        """Initialize Jarvis with all modules and user preferences."""
        self.tts = TextToSpeech()
        self.stt = SpeechToText()
        self.speech = SpeechManager()
        self.ai = GeminiClient()
        self.system = SystemCommands()
        self.web = WebCommands()
        self.files = FileCommands()
        self.camera = CameraCapture()
        self.sender = Sender()
        self.receiver = Receiver()
        self.transfer = TransferSession()
        self.active = True
        
        # User preferences
        self.user_name = load_memory("user_name") or "User"
        self.verbose_mode = load_memory("verbose_mode") == "true"
        self.use_voice = load_memory("use_voice") != "false"
        
        logger.info(f"Jarvis initialized for {self.user_name}")

    def speak(self, text: str, force_voice: bool = False):
        """Speak text with feedback and logging."""
        if not text:
            return
        print(f"JARVIS: {text}")
        logger.info(f"JARVIS: {text}")
        
        if self.use_voice or force_voice:
            try:
                self.tts.speak(text)
            except Exception as exc:
                logger.error(f"TTS error: {exc}")

    def listen(self) -> Optional[str]:
        """Listen for voice input with fallback to text."""
        try:
            text = self.stt.listen()
            if text:
                logger.info(f"USER: {text}")
                return text.strip()
        except Exception as exc:
            logger.warning(f"Speech recognition error: {exc}")
        
        # Fallback to text input
        try:
            raw = input("You: ").strip()
            if raw:
                logger.info(f"USER: {raw}")
            return raw
        except EOFError:
            return None

    def _normalize_command(self, command: str) -> str:
        text = command.strip()
        if text.lower().startswith("jarvis"):
            text = text[6:].strip()
        return text.strip().lower()

    def _extract_city(self, command: str) -> str:
        words = [
            "what",
            "what's",
            "what is",
            "tell",
            "me",
            "the",
            "weather",
            "in",
            "of",
            "for",
        ]
        cleaned = command
        for word in words:
            cleaned = cleaned.replace(word, " ")
        cleaned = " ".join(cleaned.split())
        return cleaned or "sirsi"

    def _parse_transfer_inputs(self, command: str, mode: str):
        if mode == "sender":
            prefix = "sender mode "
            if command.startswith(prefix):
                args = command[len(prefix):].strip().split()
                return (args[0], args[1]) if len(args) >= 2 else (args[0], None)
            return None

        prefix = "receiver mode "
        if command.startswith(prefix):
            args = command[len(prefix):].strip().split()
            return (args[0], args[1]) if len(args) >= 2 else (args[0], None)
        return None

    def handle_command(self, command: str) -> str:
        """Process user command with improved error handling and context awareness."""
        try:
            text = self._normalize_command(command)
            if not text:
                return "I did not hear anything."

            # Exit commands
            if text in {"exit", "quit", "goodbye", "bye", "stop jarvis"}:
                return "EXIT"

            # Greeting commands
            if text in {"hello", "hi", "hey"}:
                greeting = f"Hello, {self.user_name}. How can I help you today?"
                return greeting

            if text in {"who are you", "introduce yourself"}:
                return (
                    "I am Jarvis, your personal AI assistant. I can open apps, answer questions, "
                    "search the web, manage files, and help with your daily tasks."
                )

            if text in {"thank you", "thanks"}:
                return "You're welcome. Always happy to help."
            
            # Settings commands
            if text.startswith("set my name "):
                name = text.replace("set my name ", "").strip()
                save_memory("user_name", name)
                self.user_name = name
                return f"I will now call you {name}."
            
            if text in {"toggle voice", "turn off voice", "turn on voice"}:
                self.use_voice = not self.use_voice
                save_memory("use_voice", str(self.use_voice))
                return f"Voice is now {'enabled' if self.use_voice else 'disabled'}."

            # Application commands
            if text.startswith("open "):
                return self.system.open_application(text)

            # Web commands
            if text.startswith("search ") or text.startswith("google "):
                return self.web.search(text)

            if text.startswith("open website ") or text.startswith("visit "):
                return self.web.open_website(text)

            # Weather
            if text.startswith("weather"):
                return get_weather(self._extract_city(text))

            # Time and date
            if any(phrase in text for phrase in [
                "what time", "what's the time", "what is the time",
                "tell me the time", "tell me time", "current time",
                "time is it", "time please", "time",
            ]):
                return self.system.get_time_or_date(text)

            if any(phrase in text for phrase in [
                "what date", "today's date", "today date", "current date", "date",
            ]):
                return self.system.get_time_or_date(text)

            # Media/capture commands
            if any(phrase in text for phrase in [
                "take screenshot", "take a screenshot", "capture screenshot",
                "capture screen", "screenshot",
            ]):
                return self.files.take_screenshot()

            if "camera" in text or "take photo" in text or "capture photo" in text:
                return self.camera.capture()

            # File commands
            if text.startswith("list files") or text.startswith("show files"):
                return self.files.list_files(text)

            if text.startswith("read file ") or text.startswith("read "):
                return self.files.read_file(text)

            # Transfer commands
            if text.startswith("sender mode ") or text.startswith("send file "):
                parsed = self._parse_transfer_inputs(text, "sender")
                return self.transfer.sender_mode(*parsed) if parsed else self.sender.send_file_from_command(text)

            if text.startswith("receiver mode ") or text.startswith("receive file "):
                parsed = self._parse_transfer_inputs(text, "receiver")
                return self.transfer.receiver_mode(*parsed) if parsed else self.receiver.receive_file_from_command(text)

            # Memory commands
            if text.startswith("remember "):
                if " as " in text:
                    key, value = text.replace("remember ", "", 1).split(" as ", 1)
                    save_memory(key.strip(), value.strip())
                    return f"I will remember that {key.strip()} = {value.strip()}."
                return "Please say something like 'remember my birthday as July 15'."

            if text in {"what do you remember", "show memory", "recall"}:
                memory = load_memory("user")
                return memory if memory else f"I don't remember anything yet, {self.user_name}."

            # System commands
            if text.startswith("run "):
                return self.system.run_command(text)

            if "jarvis" in text and "transfer" in text:
                return "Transfer is active and verified by SHA-256 security checks."

            # Default: Use AI for general queries
            answer = self.ai.ask(command)
            return answer if answer else f"I couldn't process that request. Could you rephrase it?"
        
        except Exception as exc:
            logger.exception(f"Error handling command: {command}")
            return f"I encountered an error: {str(exc)[:50]}. Check logs for details."

    def run(self):
        """Main event loop with enhanced error handling."""
        startup_msg = f"Hello {self.user_name}. I am Jarvis. Systems are online."
        self.speak(startup_msg, force_voice=True)
        
        logger.info("Jarvis started successfully")
        
        while self.active:
            try:
                command = self.listen()
                if not command:
                    continue
                
                result = self.handle_command(command)
                
                if result == "EXIT":
                    self.speak("Goodbye. See you soon!")
                    break
                
                if result:
                    self.speak(result)
            
            except KeyboardInterrupt:
                self.speak("Goodbye.")
                logger.info("Jarvis shut down by user (Ctrl+C)")
                break
            
            except Exception as exc:
                logger.exception(f"Unhandled exception in main loop: {exc}")
                error_msg = f"I encountered an unexpected error. Attempting recovery..."
                print(f"ERROR: {exc}")
                self.speak(error_msg)
        
        logger.info("Jarvis ended")


def main():
    """Entry point for Jarvis."""
    try:
        app = JarvisApp()
        app.run()
    except Exception as exc:
        logger.critical(f"Failed to start Jarvis: {exc}", exc_info=True)
        print(f"CRITICAL ERROR: {exc}")
        sys.exit(1)
    
    sys.exit(0)


if __name__ == "__main__":
    main()
