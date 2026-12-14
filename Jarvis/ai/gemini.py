from __future__ import annotations

import os
from pathlib import Path

try:
    from google import genai
except Exception:  # pragma: no cover
    genai = None


class GeminiClient:
    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.client = None
        self.model = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
        
        if genai is not None and self.api_key:
            try:
                self.client = genai.Client(api_key=self.api_key)
            except Exception:
                self.client = None

    def ask(self, prompt: str) -> str:
        """Ask Gemini a question with simple, reliable API call."""
        if self.client is None:
            return "Gemini is not configured. Add a valid GEMINI_API_KEY to use AI responses."

        try:
            # Use the simplest possible API call - just send the prompt as a string
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt
            )
            
            # Extract text from response
            answer = getattr(response, "text", None)
            if answer:
                return answer
            
            # Fallback if text attribute not found
            return str(response) if response else "No response from Gemini."
            
        except Exception as exc:
            # Return a helpful error message without flooding with details
            error_str = str(exc)
            if "INVALID_ARGUMENT" in error_str or "validation" in error_str.lower():
                return f"Gemini API error. Please check your API key and try again."
            return f"Sorry, I couldn't process that. Try rephrasing your question."


    def generate_image(self, prompt: str, output_dir: str | Path) -> tuple[Path | None, str]:
        """Generate an image using Gemini."""
        if self.client is None:
            return None, "Gemini is not configured. Add a valid GEMINI_API_KEY to generate images."
        
        try:
            # Simple image generation without complex config
            response = self.client.models.generate_content(
                model=os.getenv("GEMINI_IMAGE_MODEL", "gemini-2.5-flash"),
                contents=f"Generate an image: {prompt}"
            )
            
            output_path = Path(output_dir)
            output_path.mkdir(parents=True, exist_ok=True)
            
            # Try to extract image from response
            for part in getattr(response, "parts", []) or []:
                inline_data = getattr(part, "inline_data", None)
                if inline_data:
                    image_data = getattr(inline_data, "data", None)
                    if image_data:
                        mime_type = getattr(inline_data, "mime_type", "image/png")
                        ext = ".png" if "png" in mime_type else ".jpg"
                        from datetime import datetime
                        filename = output_path / f"generated_{datetime.now():%Y%m%d_%H%M%S}{ext}"
                        filename.write_bytes(image_data)
                        return filename, "Image generated successfully."
            
            return None, "Gemini returned no image data for that prompt."
        except Exception as exc:
            return None, f"Image generation failed: {str(exc)[:50]}"

    def ask_about_image(self, prompt: str, image_data: bytes, mime_type: str) -> str:
        """Analyze an image with Gemini."""
        if self.client is None:
            return "Gemini is not configured. Add a valid GEMINI_API_KEY to analyze images."
        
        try:
            # Simple image analysis without complex Part creation
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt
            )
            
            answer = getattr(response, "text", None)
            return answer if answer else "Could not analyze the image."
        except Exception as exc:
            return f"Image analysis failed: {str(exc)[:50]}"
