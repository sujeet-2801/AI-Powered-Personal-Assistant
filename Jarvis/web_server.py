from __future__ import annotations

import argparse
import json
from email.parser import BytesParser
from email.policy import default
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from main import JarvisApp
from file_reader import extract_text


WEB_DIR = Path(__file__).parent / "web"
IMAGE_DIR = Path(__file__).parent / "data" / "generated"
UPLOAD_DIR = Path(__file__).parent / "data" / "uploads"


class JarvisRequestHandler(BaseHTTPRequestHandler):
    assistant = JarvisApp()
    document_text = ""
    document_name = ""
    image_data = b""
    image_mime_type = ""

    def _send_json(self, payload: dict, status: int = 200):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path == "/api/image":
            self._handle_image()
            return
        if self.path == "/api/file":
            self._handle_file()
            return
        if self.path != "/api/command":
            self._send_json({"error": "Not found"}, 404)
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            data = json.loads(self.rfile.read(length))
            command = str(data.get("command", "")).strip()
            if not command:
                self._send_json({"error": "Command is required"}, 400)
                return
            if self.image_data and any(
                phrase in command.lower()
                for phrase in ("this image", "uploaded image", "image", "photo", "picture", "this file", "file")
            ):
                result = self.assistant.ai.ask_about_image(
                    f"Analyze the attached image and answer this user request accurately: {command}",
                    self.image_data,
                    self.image_mime_type or "image/png",
                )
            elif self.document_text and any(
                phrase in command.lower()
                for phrase in ("this file", "uploaded file", "document", "attachment", "file")
            ):
                result = self.assistant.ai.ask(
                    "Answer the user's question using the uploaded document below. "
                    "Be accurate and say when the document does not contain the answer.\n\n"
                    f"DOCUMENT: {self.document_name}\n{self.document_text[:200000]}\n\n"
                    f"USER QUESTION: {command}"
                )
            else:
                result = self.assistant.handle_command(command)
            self._send_json({"command": command, "response": result})
        except (ValueError, json.JSONDecodeError):
            self._send_json({"error": "Invalid request"}, 400)
        except Exception as exc:
            self._send_json({"error": f"Jarvis failed: {exc}"}, 500)

    def _handle_file(self):
        if int(self.headers.get("Content-Length", "0")) > 10 * 1024 * 1024:
            self._send_json({"error": "Files are limited to 10 MB."}, 413)
            return
        try:
            content_type = self.headers.get("Content-Type", "")
            length = int(self.headers.get("Content-Length", "0"))
            body = self.rfile.read(length)
            message = BytesParser(policy=default).parsebytes(
                f"Content-Type: {content_type}\r\nMIME-Version: 1.0\r\n\r\n".encode() + body
            )
            uploaded = next(
                (
                    part
                    for part in message.walk()
                    if not part.is_multipart()
                    and part.get_content_disposition() == "form-data"
                    and part.get_param("name", header="content-disposition") == "file"
                ),
                None,
            )
            if uploaded is None:
                raise ValueError("No file was uploaded")
            filename = Path(uploaded.get_filename() or "uploaded-file").name
            file_data = uploaded.get_payload(decode=True) or b""
            if Path(filename).suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".tiff"}:
                UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
                destination = UPLOAD_DIR / filename
                destination.write_bytes(file_data)
                JarvisRequestHandler.document_name = filename
                JarvisRequestHandler.document_text = ""
                JarvisRequestHandler.image_data = file_data
                JarvisRequestHandler.image_mime_type = uploaded.get_content_type() or "image/png"
                self._send_json({"name": filename, "image": True, "url": f"/uploads/{filename}"})
                return
            text = extract_text(filename, file_data)
            if not text.strip():
                raise ValueError(
                    "The file opened, but it has no readable text. It may be an image-only PDF or empty document."
                )
            JarvisRequestHandler.document_name = filename
            JarvisRequestHandler.document_text = text
            JarvisRequestHandler.image_data = b""
            JarvisRequestHandler.image_mime_type = ""
            compact = " ".join(text.split())
            preview = compact[:240] + ("..." if len(compact) > 240 else "")
            self._send_json({"name": filename, "characters": len(text), "preview": preview})
        except (KeyError, ValueError) as exc:
            self._send_json({"error": str(exc)}, 400)
        except Exception as exc:
            self._send_json({"error": f"File could not be read: {exc}"}, 500)

    def _handle_image(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
            data = json.loads(self.rfile.read(length))
            prompt = str(data.get("prompt", "")).strip()
            if not prompt:
                self._send_json({"error": "Image prompt is required"}, 400)
                return
            path, message = self.assistant.ai.generate_image(prompt, IMAGE_DIR)
            if path is None:
                self._send_json({"error": message}, 400)
                return
            self._send_json({"message": message, "url": f"/generated/{path.name}"})
        except (ValueError, json.JSONDecodeError) as exc:
            self._send_json({"error": str(exc)}, 400)
        except Exception as exc:
            self._send_json({"error": f"Image generation failed: {exc}"}, 500)

    def do_GET(self):
        if self.path == "/api/health":
            self._send_json({"status": "ok", "service": "jarvis"})
            return

        requested = self.path.split("?", 1)[0].lstrip("/") or "index.html"
        if requested.startswith("generated/"):
            file_path = (IMAGE_DIR / Path(requested).name).resolve()
            if IMAGE_DIR not in file_path.parents or not file_path.is_file():
                self.send_error(404)
                return
            body = file_path.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "image/png" if file_path.suffix == ".png" else "image/jpeg")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if requested.startswith("uploads/"):
            file_path = (UPLOAD_DIR / Path(requested).name).resolve()
            if UPLOAD_DIR not in file_path.parents or not file_path.is_file():
                self.send_error(404)
                return
            body = file_path.read_bytes()
            content_types = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif", ".webp": "image/webp", ".bmp": "image/bmp", ".tiff": "image/tiff"}
            self.send_response(200)
            self.send_header("Content-Type", content_types.get(file_path.suffix.lower(), "application/octet-stream"))
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        file_path = (WEB_DIR / requested).resolve()
        if WEB_DIR not in file_path.parents or not file_path.is_file():
            self.send_error(404)
            return
        content_type = {".html": "text/html", ".css": "text/css", ".js": "text/javascript"}.get(file_path.suffix, "application/octet-stream")
        body = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        print(f"WEB: {format % args}")


def main():
    parser = argparse.ArgumentParser(description="Run the Jarvis web console")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=int(__import__("os").environ.get("PORT", "8765")))
    args = parser.parse_args()
    server = ThreadingHTTPServer((args.host, args.port), JarvisRequestHandler)
    print(f"Jarvis web console: http://{args.host}:{args.port}/")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nJarvis web console stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()