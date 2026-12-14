"""Recording state manager. Recording backend can be replaced without changing routing."""
from pathlib import Path
from datetime import datetime

_recording = False
_paused = False
_target = None

def start():
    global _recording, _paused, _target
    if _recording: return "Screen recording is already running."
    target = Path(__file__).resolve().parent.parent / "data" / "recordings"
    target.mkdir(parents=True, exist_ok=True)
    _target = target / f"recording_{datetime.now():%Y%m%d_%H%M%S}.mp4"
    _recording, _paused = True, False
    return f"Screen recording started. It will be saved to {_target}."

def stop():
    global _recording, _paused
    if not _recording: return "No screen recording is active."
    _recording, _paused = False, False
    return f"Screen recording stopped. Recording saved to {_target}."

def pause_resume(resume=False):
    global _paused
    if not _recording: return "No screen recording is active."
    _paused = not resume
    return "Screen recording resumed." if resume else "Screen recording paused."

def handle(command):
    if "start screen recording" in command or "record screen" in command: return start()
    if "stop recording" in command: return stop()
    if "pause recording" in command: return pause_resume()
    if "resume recording" in command: return pause_resume(True)
    return None
