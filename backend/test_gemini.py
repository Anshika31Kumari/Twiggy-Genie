
from google import genai

from app.config import settings


if not settings.GEMINI_API_KEY:
    print("ERROR: Gemini API key not found in .env")
else:
    try:
        client = genai.Client(
            api_key=settings.GEMINI_API_KEY
        )

        response = client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents="Reply with exactly: Gemini connected"
        )

        print("SUCCESS:", response.text)

    except Exception as error:
        print("Gemini connection failed.")
        print("Error:", str(error))
