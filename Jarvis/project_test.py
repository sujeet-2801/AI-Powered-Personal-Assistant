import os
from google import genai

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise EnvironmentError("GEMINI_API_KEY is not set.")

print("API Key starts with:", api_key[:8])

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

models = [m.name for m in client.models.list()]

print("Available models:")
for m in models[:10]:
    print("-", m)

response = client.models.generate_content(
    model="gemini-3.5-flash",
    contents="Reply with only: Hello"
)

print(response.text)