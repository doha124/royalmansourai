from typing import Any, Optional
from pathlib import Path

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from agents.intent_manager import IntentManager
from agents.language_agent import LanguageAgent
from agents.memory_agent import MemoryAgent
from agents.rag_agent import RAGAgent
from agents.faq_agent import FAQAgent
from agents.reservation_agent import ReservationAgent
from agents.recommendation_agent_wrapper import RecommendationAgent


class UserRequest(BaseModel):
    session_id: str
    question: str


class UserResponse(BaseModel):
    agent: str
    intent: str
    language: str
    response: str
    agent_data: Optional[dict[str, Any]] = None
    intent_scores: Optional[dict[str, float]] = None


router = APIRouter()

memory_agent = MemoryAgent(storage_path="./data/conversation_memory.json")
language_agent = LanguageAgent()
intent_manager = IntentManager()

faq_agent = FAQAgent()

agents = {
    "reservation": ReservationAgent(),
    "recommendation": RecommendationAgent(),
    "rag": RAGAgent(),
}


@router.post("/chat", response_model=UserResponse)
def chat(request: UserRequest):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="La question ne peut pas être vide.")

    conversation_context = memory_agent.build_context_text(request.session_id)
    detected_language = language_agent.detect_language(request.question)

    # FAQ agent is checked first and short-circuited if a response exists.
    faq_result = faq_agent.answer(request.question, conversation_context)
    if isinstance(faq_result, dict) and faq_result.get("needs_fallback") is False:
        answer = faq_result["answer"]
        agent_data = faq_result.get("agent_data")
        memory_agent.append_message(request.session_id, "user", request.question)
        memory_agent.append_message(request.session_id, "assistant", answer)
        return UserResponse(
            agent="FAQAgent",
            intent="faq",
            language=detected_language,
            response=answer,
            agent_data=agent_data,
            intent_scores={"faq": 1.0},
        )

    classification = intent_manager.classify(request.question, conversation_context)
    intent = classification.intent
    intent_scores = classification.scores

    selected_agent = agents.get(intent, agents["rag"])

    memory_agent.append_message(request.session_id, "user", request.question)

    result = selected_agent.answer(request.question, conversation_context)
    if isinstance(result, dict):
        answer = result.get("answer", "")
        agent_data = {k: v for k, v in result.items() if k != "answer"}
    else:
        answer = result
        agent_data = None

    memory_agent.append_message(request.session_id, "assistant", answer)

    return UserResponse(
        agent=selected_agent.__class__.__name__,
        intent=intent,
        language=detected_language,
        response=answer,
        agent_data=agent_data,
        intent_scores=intent_scores,
    )
