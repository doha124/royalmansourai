from __future__ import annotations
from typing import Any, Optional

from dotenv import load_dotenv
import os

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")


class LLMService:
    """Service partagé pour tous les appels vers le LLM externe."""

    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or GROQ_API_KEY

    def generate(self, prompt: str, model: str = "groq-1") -> str:
        if not self.api_key:
            raise RuntimeError("GROQ_API_KEY is requis pour le service LLM.")

        # Remplacer par le client réel Groq ou un wrapper adapté.
        from groq import GroqClient

        client = GroqClient(api_key=self.api_key)
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
        )
        return response.choices[0].message.content
