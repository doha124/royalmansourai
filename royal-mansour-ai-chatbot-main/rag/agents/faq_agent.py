from __future__ import annotations
from typing import Optional

from predefined_utils import find_predefined_answer


class FAQAgent:
    """Agent responsable des réponses prédéfinies (FAQ) sans recours au LLM."""

    def answer(self, question: str, conversation_context: str | None = None) -> dict[str, object]:
        answer = find_predefined_answer(question)
        if answer:
            return {
                "answer": answer,
                "agent_data": {
                    "source": "predefined_faq",
                    "question": question,
                },
                "needs_fallback": False,
            }

        return {
            "answer": None,
            "agent_data": {
                "source": "predefined_faq",
                "question": question,
            },
            "needs_fallback": True,
        }
