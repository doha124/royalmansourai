from tester_recherche import rechercher_documents
from generation import generer_reponse

try:
    from models.reranker import Reranker
except Exception:
    Reranker = None


class RAGAgent:
    def retrieve(self, question: str, conversation_context: str | None = None) -> dict[str, object]:
        documents, scores = rechercher_documents(question)
        return {
            "question": question,
            "conversation_context": conversation_context,
            "documents": documents,
            "scores": scores,
        }

    def build_context(self, documents: list[str], conversation_context: str | None = None) -> str:
        context_sections = []
        if conversation_context:
            context_sections.append("CONTEXTE CONVERSATIONNEL :\n" + conversation_context)
        if documents:
            context_sections.append("CONTEXTE DOCUMENTAIRE :\n" + "\n\n".join(documents))
        return "\n\n".join(context_sections).strip()

    def generate(self, retrieval_result: dict[str, object]) -> dict[str, object]:
        documents = retrieval_result.get("documents", [])
        scores = retrieval_result.get("scores", [])
        question = retrieval_result.get("question", "")
        conversation_context = retrieval_result.get("conversation_context")
        documents = retrieval_result.get("documents", [])
        scores = retrieval_result.get("scores", [])
        question = retrieval_result.get("question", "")
        conversation_context = retrieval_result.get("conversation_context")

        needs_fallback = False
        if not documents:
            needs_fallback = True
        elif scores:
            max_score = max(scores)
            if isinstance(max_score, (int, float)) and max_score < 0.15:
                needs_fallback = True

        if not documents:
            return {
                "answer": (
                    "Je n'ai pas cette information à disposition. "
                    "N'hésitez pas à contacter notre équipe au +212 (0) 529 80 80 80 "
                    "pour toute question complémentaire."
                ),
                "agent_data": {
                    "documents": [],
                    "scores": [],
                    "needs_fallback": True,
                },
                "needs_fallback": True,
            }

        # if a reranker is available, use it to reorder documents and update scores
        if Reranker is not None:
            try:
                rer = Reranker()
                reranked = rer.rerank(question, documents)
                if reranked:
                    documents = [d for d, s in reranked]
                    scores = [s for d, s in reranked]
            except Exception:
                pass

        context_text = self.build_context(documents, conversation_context)
        answer = generer_reponse(question, documents, conversation_context)
        return {
            "answer": answer,
            "agent_data": {
                "documents": documents,
                "scores": scores,
                "context": context_text,
                "needs_fallback": needs_fallback,
            },
            "needs_fallback": needs_fallback,
        }

    def answer(self, question: str, conversation_context: str | None = None) -> dict[str, object]:
        retrieval_result = self.retrieve(question, conversation_context)
        return self.generate(retrieval_result)
