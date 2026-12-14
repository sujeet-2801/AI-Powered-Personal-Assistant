"""Clipboard access with a small in-process history."""
_history = []
try:
    import pyperclip
except ImportError: pyperclip = None
def read():
    if pyperclip is None: return "Clipboard support requires pyperclip."
    try: return pyperclip.paste() or "Clipboard is empty."
    except Exception as exc: return f"Unable to read clipboard: {exc}"
def clear():
    if pyperclip is None: return "Clipboard support requires pyperclip."
    pyperclip.copy(""); return "Clipboard cleared."
def handle(command):
    if command in {"read clipboard", "what is in my clipboard"}: return read()
    if "clear clipboard" in command: return clear()
    if "clipboard history" in command: return "Clipboard history is empty." if not _history else "; ".join(_history[-5:])
    return None
