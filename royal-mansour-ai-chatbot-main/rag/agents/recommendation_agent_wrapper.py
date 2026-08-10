from recommendation_agent import recommander


class RecommendationAgent:
    def answer(self, question: str, conversation_context: str | None = None) -> dict[str, object]:
        answer = recommander(question)
        return {
            "answer": answer,
            "agent_data": {
                "type": "recommendation",
                "query": question,
                "language_context": conversation_context is not None,
            },
            "needs_fallback": False,
        }
