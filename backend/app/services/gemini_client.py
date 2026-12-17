
from google import genai

from app.config import settings


def generate_with_gemini(prompt: str) -> str:
    if not prompt or not prompt.strip():
        raise ValueError("The prompt cannot be empty")

    if settings.gemini_api_key is None:
        raise RuntimeError("GEMINI_API_KEY is not configured")

    api_key = settings.gemini_api_key.get_secret_value()

    with genai.Client(api_key=api_key) as client:
        response = client.interactions.create(
            model=settings.gemini_model,
            input=prompt,
            store=False,
        )

    generated_text = response.output_text

    if not isinstance(generated_text, str) or not generated_text.strip():
        raise RuntimeError("Gemini returned an empty response")

    return generated_text.strip()
