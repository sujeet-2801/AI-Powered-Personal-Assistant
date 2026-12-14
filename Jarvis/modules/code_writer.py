import os
import re
from datetime import datetime
from pathlib import Path

from modules.ai import GeminiClient


OUTPUT_DIR = Path(__file__).resolve().parent.parent / "generated_code"

LANGUAGE_EXTENSIONS = {
    "python": ".py",
    "py": ".py",
    "javascript": ".js",
    "js": ".js",
    "typescript": ".ts",
    "ts": ".ts",
    "html": ".html",
    "css": ".css",
    "java": ".java",
    "c++": ".cpp",
    "cpp": ".cpp",
    "c": ".c",
    "c#": ".cs",
    "cs": ".cs",
    "go": ".go",
    "rust": ".rs",
    "php": ".php",
    "sql": ".sql",
    "bash": ".sh",
    "shell": ".sh",
    "powershell": ".ps1",
    "json": ".json",
    "yaml": ".yaml",
}


def _safe_slug(text: str, default: str = "generated_code") -> str:
    text = re.sub(r"[^a-zA-Z0-9]+", "_", text.lower()).strip("_")
    text = re.sub(r"_+", "_", text)
    return (text[:48] or default).strip("_")


def _guess_extension(request: str, language: str | None) -> str:
    search_text = f"{language or ''} {request}".lower()
    for key, extension in LANGUAGE_EXTENSIONS.items():
        if re.search(rf"\b{re.escape(key)}\b", search_text):
            return extension
    return ".txt"


def _extract_code_block(response_text: str) -> tuple[str, str | None]:
    blocks = re.findall(r"```([a-zA-Z0-9+#.-]*)\s*\n(.*?)```", response_text, re.S)
    if not blocks:
        return response_text.strip(), None

    language, code = max(blocks, key=lambda item: len(item[1]))
    return code.strip(), (language.strip().lower() or None)


def _build_prompt(request: str) -> str:
    return f"""
You are a senior software engineer. Write complete, working code for this request:

{request}

Rules:
- Return the main code in one fenced code block.
- Make the code practical and runnable.
- Include imports, setup, and error handling where useful.
- Keep explanations outside the code brief.
- Do not use placeholder comments instead of real implementation.
""".strip()


def write_code(request: str) -> str:
    request = (request or "").strip()
    if not request:
        return "Tell me what code you want me to write."

    client = GeminiClient()
    response_text = client.ask(_build_prompt(request))
    if not response_text or response_text.startswith("Sorry, the AI service"):
        return response_text

    code, language = _extract_code_block(response_text)
    if not code:
        return "I could not generate usable code for that request."

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    extension = _guess_extension(request, language)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_name = f"{_safe_slug(request)}_{timestamp}{extension}"
    output_path = OUTPUT_DIR / file_name

    output_path.write_text(code + os.linesep, encoding="utf-8")
    return f"I wrote the code to {output_path}."
