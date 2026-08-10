from typing import TypedDict


class LanguageAgent:
    LANGUAGE_KEYWORDS: dict[str, list[str]] = {
        "fr": [
            "bonjour",
            "réservation",
            "réserver",
            "restaurant",
            "spa",
            "excursion",
            "piscine",
            "hébergement",
            "chambre",
            "suite",
            "arrivée",
            "départ",
            "bagages",
            "service",
        ],
        "en": [
            "hello",
            "booking",
            "reservation",
            "restaurant",
            "spa",
            "flight",
            "airport",
            "room",
            "check-in",
            "check out",
            "pool",
            "breakfast",
        ],
    }

    def detect_language(self, text: str) -> str:
        normalized = text.lower()
        scores = {lang: 0 for lang in self.LANGUAGE_KEYWORDS}
        for lang, keywords in self.LANGUAGE_KEYWORDS.items():
            for keyword in keywords:
                if keyword in normalized:
                    scores[lang] += 1
        best = max(scores, key=scores.get)
        if scores[best] == 0:
            return "fr"
        return best

    def prepare_message(self, text: str, language: str) -> str:
        return text

    def normalize_response(self, text: str, language: str) -> str:
        return text
