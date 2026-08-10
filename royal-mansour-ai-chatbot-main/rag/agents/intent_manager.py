from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

from agents.agent_router import AgentRouter
from models.intent_classifier import IntentClassifier


@dataclass
class IntentResult:
    intent: str
    scores: dict[str, float]
    lexical_scores: dict[str, float]
    model_scores: Optional[dict[str, float]] = None


class IntentManager:
    """Gère la classification d'intention pour l'orchestrateur."""

    DEFAULT_MODEL_PATH = Path("./models/artifacts/intent_clf.joblib")
    MODEL_CONFIDENCE_THRESHOLD = 0.6
    MODEL_ALPHA = 0.5

    def __init__(self, classifier_path: str | Path | None = None):
        self.router = AgentRouter()
        self.classifier: Optional[IntentClassifier] = None
        self.classifier_path = Path(classifier_path or self.DEFAULT_MODEL_PATH)
        self._load_classifier()

    def _load_classifier(self) -> None:
        if self.classifier_path.exists():
            try:
                self.classifier = IntentClassifier.load(self.classifier_path)
            except Exception:
                self.classifier = None
        else:
            self.classifier = None

    def classify(self, question: str, context: str | None = None) -> IntentResult:
        lexical_scores = self.router.score_intents(question, context or "")
        model_scores: Optional[dict[str, float]] = None
        if self.classifier is not None:
            try:
                model_scores = self.classifier.predict_proba(question)
            except Exception:
                model_scores = None

        intent = self._choose_intent(lexical_scores, model_scores)
        scores = self._combine_scores(lexical_scores, model_scores)
        return IntentResult(
            intent=intent,
            scores=scores,
            lexical_scores=lexical_scores,
            model_scores=model_scores,
        )

    def _choose_intent(
        self,
        lexical_scores: dict[str, float],
        model_scores: Optional[dict[str, float]],
    ) -> str:
        if model_scores:
            top_intent = max(model_scores, key=model_scores.get)
            top_conf = float(model_scores.get(top_intent, 0.0))
            if top_conf >= self.MODEL_CONFIDENCE_THRESHOLD:
                return top_intent

        combined = self._combine_scores(lexical_scores, model_scores)
        if combined:
            return max(combined, key=combined.get)

        return self.router.determine_intent("", "")

    def _combine_scores(
        self,
        lexical_scores: dict[str, float],
        model_scores: Optional[dict[str, float]],
    ) -> dict[str, float]:
        if model_scores is None:
            return lexical_scores.copy()

        scores: dict[str, float] = {}
        max_lex = max(lexical_scores.values()) if lexical_scores else 1.0
        for key in set(lexical_scores) | set(model_scores):
            lex_norm = (lexical_scores.get(key, 0.0) / max_lex) if max_lex else 0.0
            model_val = model_scores.get(key, 0.0)
            scores[key] = self.MODEL_ALPHA * model_val + (1 - self.MODEL_ALPHA) * lex_norm
        return scores
