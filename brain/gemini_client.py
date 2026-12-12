from google import genai
from config.settings import GEMINI_API_KEY, GEMINI_MODEL
from brain.gemini_client import GeminiClient


class GeminiClient:

    def __init__(self):

        if not GEMINI_API_KEY:
            raise RuntimeError("Gemini API key missing.")

        self.client = genai.Client(
            api_key=GEMINI_API_KEY
        )

        self.model = GEMINI_MODEL

    def ask(self, prompt):

        try:

            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt
            )

            if response.text:
                return response.text.strip()

            return "No response received."

        except Exception as error:

            print("ARIS AI ERROR:", error)

            return "AI service temporarily unavailable."
