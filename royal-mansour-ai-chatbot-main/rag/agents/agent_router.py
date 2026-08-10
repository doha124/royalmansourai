from typing import Literal


Intent = Literal["reservation", "recommendation", "rag"]


class AgentRouter:
    RESERVATION_KEYWORDS = [
        "réservation",
        "réserver",
        "booking",
        "check in",
        "check-in",
        "check out",
        "arrivée",
        "départ",
        "date",
        "nuit",
    ]

    RECOMMENDATION_KEYWORDS = [
        "recommande",
        "recommander",
        "recommend",
        "restaurant",
        "activité",
        "activités",
        "spa",
        "excursion",
        "visite",
        "ateliers",
        "shopping",
    ]

    RAG_KEYWORDS = [
        "histoire",
        "informations",
        "suites",
        "chambre",
        "palais",
        "service",
        "destination",
        "tradition",
        "culture",
        "experience",
        "expérience",
        "royal mansour",
        "palais royal",
    ]

    def score_intents(self, message: str, context: str = "") -> dict[str, float]:
        """Return a scored dictionary for each intent based on lexical features and context."""
        text = message.lower()

        # base weights for categories
        weights = {"reservation": 2.0, "recommendation": 1.5, "rag": 1.0}
        scores = {k: 0.0 for k in weights}

        # count keyword occurrences with weights
        for kw in self.RESERVATION_KEYWORDS:
            if kw in text:
                scores["reservation"] += weights["reservation"]

        for kw in self.RECOMMENDATION_KEYWORDS:
            if kw in text:
                scores["recommendation"] += weights["recommendation"]

        for kw in self.RAG_KEYWORDS:
            if kw in text:
                scores["rag"] += weights["rag"]

        # phrase-level boosts for clearer intents
        reservation_phrases = [
            "je veux réserver",
            "je voudrais réserver",
            "réserver une table",
            "réserver",
            "book a table",
            "book",
        ]
        for phrase in reservation_phrases:
            if phrase in text:
                scores["reservation"] += 3.0

        recommendation_phrases = ["je recommande", "tu recommandes", "où manger", "que faire"]
        for phrase in recommendation_phrases:
            if phrase in text:
                scores["recommendation"] += 2.0

        # context boost (conversation history mentions)
        if context:
            ctx = context.lower()
            if "réservation" in ctx or "booking" in ctx:
                scores["reservation"] += 1.0
            if "restaurant" in ctx or "spa" in ctx:
                scores["recommendation"] += 0.5
            if "royal mansour" in ctx or "hôtel" in ctx:
                scores["rag"] += 0.4

        # small length/structure heuristic: generic questions can be knowledge requests
        if any(tok in text for tok in ["où", "quel", "quelle", "combien", "quand", "comment"]):
            scores["rag"] += 0.3

        # normalize scores by total tokens to reduce bias on long inputs
        token_count = max(1, len(text.split()))
        for k in scores:
            scores[k] = scores[k] / token_count

        return scores

    def determine_intent(self, message: str, context: str = "") -> Intent:
        """Choose the best intent using scored values and a small confidence threshold."""
        scores = self.score_intents(message, context)
        best = max(scores, key=scores.get)
        if scores[best] < 0.08:
            return "rag"
        return best
