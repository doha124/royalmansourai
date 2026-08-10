from __future__ import annotations
import re
from typing import Dict, Optional

from agents.zenchef_api import ZenChefAPI


class ReservationAgent:
    REQUIRED_FIELDS = [
        "nom",
        "telephone",
        "email",
        "restaurant",
        "date",
        "heure",
        "personnes",
    ]

    PHONE_PATTERN = r"(\+?\d[\d\s\-]{8,}\d)"

    def __init__(self):
        self.booking_data: Dict[str, Optional[str]] = {field: None for field in self.REQUIRED_FIELDS}
        self.zenchef = ZenChefAPI()

    @staticmethod
    def normalize_text(text: str) -> str:
        return text.lower().strip()

    @staticmethod
    def extract_phone(text: str) -> Optional[str]:
        matches = re.findall(ReservationAgent.PHONE_PATTERN, text)
        return matches[0].strip() if matches else None

    def extract_booking_info(self, text: str) -> None:
        text_lower = text.lower()
        patterns = {
            "nom": r"nom[:\s]+([a-zàâäéèêëîïôöùûüÿç' -]+)",
            "email": r"([\w\.-]+@[\w\.-]+)",
            "restaurant": r"(sesamo|la grande table marocaine|la grande brasserie|le jardin)",
            "date": r"(\d{2}/\d{2}/\d{4})",
            "heure": r"(\d{1,2}h(?:\d{2})?)",
            "personnes": r"(\d+) ?(?:personnes|pers|invités|invites|guests)",
        }

        phone = self.extract_phone(text)
        if phone:
            self.booking_data["telephone"] = phone

        for field, pattern in patterns.items():
            if self.booking_data[field]:
                continue
            match = re.search(pattern, text_lower)
            if match:
                self.booking_data[field] = match.group(1).strip()

        if "reservation" in text_lower and "restaurant" not in self.booking_data:
            self.booking_data["restaurant"] = self.booking_data.get("restaurant")

    def get_missing_fields(self) -> list[str]:
        return [field for field, value in self.booking_data.items() if not value]

    def format_missing_fields(self, missing: list[str]) -> str:
        labels = {
            "nom": "votre nom",
            "telephone": "votre numéro de téléphone",
            "email": "votre email",
            "restaurant": "le restaurant souhaité",
            "date": "la date de réservation",
            "heure": "l'heure souhaitée",
            "personnes": "le nombre de personnes",
        }
        return ", ".join(labels.get(field, field) for field in missing)

    def build_history_message(self, profile: Dict[str, Optional[str]]) -> str:
        history = profile.get("history", [])
        if not history:
            return "Je n'ai pas retrouvé d'historique de réservation pour ce numéro."

        lines = ["J'ai trouvé votre historique de réservation :"]
        for entry in history[-3:]:
            restaurant = entry.get("restaurant", "restaurant")
            date = entry.get("date", "date inconnue")
            heure = entry.get("heure", "heure inconnue")
            personnes = entry.get("personnes", "nombre inconnu")
            lines.append(f"- {restaurant} le {date} à {heure} pour {personnes} pers.")

        return " ".join(lines)

    def answer(self, question: str, conversation_context: str | None = None) -> dict[str, object]:
        self.extract_booking_info(question)

        if not self.booking_data["telephone"]:
            phone_in_context = self.extract_phone(conversation_context or "")
            if phone_in_context:
                self.booking_data["telephone"] = phone_in_context

        if not self.booking_data["telephone"]:
            answer = (
                "Pour démarrer la réservation, merci de me communiquer votre numéro de téléphone. "
                "Je vérifierai ensuite si vous avez déjà un profil existant sur Zenchef."
            )
            return {
                "answer": answer,
                "agent_data": {
                    "intent": "reservation",
                    "missing_fields": ["telephone"],
                    "phone_found": False,
                },
                "needs_fallback": False,
            }

        profile = self.zenchef.find_customer_by_phone(self.booking_data["telephone"])
        if profile:
            history_message = self.build_history_message(profile)
        else:
            profile = self.zenchef.create_customer_profile(
                phone=self.booking_data["telephone"],
                name=self.booking_data.get("nom"),
                email=self.booking_data.get("email"),
            )
            history_message = (
                "Je crée un nouveau profil client pour vous dans notre système Zenchef. "
                "Je vais ensuite finaliser la réservation sur WhatsApp."
            )

        missing = self.get_missing_fields()
        if missing:
            missing_label = self.format_missing_fields(missing)
            answer = (
                f"{history_message} "
                f"Il me manque encore les informations suivantes : {missing_label}."
            )
            return {
                "answer": answer,
                "agent_data": {
                    "intent": "reservation",
                    "missing_fields": missing,
                    "phone_found": True,
                    "profile_found": bool(profile and profile.get("history")),
                },
                "needs_fallback": False,
            }

        reservation = {
            "restaurant": self.booking_data["restaurant"],
            "date": self.booking_data["date"],
            "heure": self.booking_data["heure"],
            "personnes": self.booking_data["personnes"],
        }
        self.zenchef.add_reservation(self.booking_data["telephone"], reservation)

        answer = (
            f"Très bien, votre réservation pour {reservation['personnes']} personnes au restaurant "
            f"{reservation['restaurant']} le {reservation['date']} à {reservation['heure']} est prête à être confirmée. "
            "Je vous invite maintenant à poursuivre cette réservation sur WhatsApp afin que notre équipe puisse finaliser et envoyer la confirmation. "
            "Conservez bien cette conversation, votre historique est gardé en mémoire."
        )
        return {
            "answer": answer,
            "agent_data": {
                "intent": "reservation",
                "reservation": reservation,
                "phone": self.booking_data["telephone"],
                "profile_found": bool(profile and profile.get("history")),
            },
            "needs_fallback": False,
        }
