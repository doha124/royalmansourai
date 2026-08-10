from __future__ import annotations
from pathlib import Path
import json
import re
from typing import Any, Dict, List, Optional


class ZenChefAPI:
    DEFAULT_PATH = Path("./data/zenchef_customers.json")
    DEFAULT_RESTAURANTS = [
        "Sesamo",
        "La Grande Table Marocaine",
        "La Grande Brasserie",
        "Le Jardin",
    ]

    def __init__(self, storage_path: str | Path | None = None):
        self.storage_path = Path(storage_path) if storage_path else self.DEFAULT_PATH
        self.data: Dict[str, Any] = {"customers": {}, "restaurants": self.DEFAULT_RESTAURANTS}
        self._load()

    def _load(self) -> None:
        if not self.storage_path.exists():
            self.storage_path.parent.mkdir(parents=True, exist_ok=True)
            self._save()
            return

        try:
            with open(self.storage_path, "r", encoding="utf-8") as handle:
                self.data = json.load(handle)
        except (json.JSONDecodeError, OSError):
            self.data = {"customers": {}, "restaurants": self.DEFAULT_RESTAURANTS}

    def _save(self) -> None:
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.storage_path, "w", encoding="utf-8") as handle:
            json.dump(self.data, handle, ensure_ascii=False, indent=2)

    @staticmethod
    def normalize_phone(phone: str) -> str:
        clean = re.sub(r"[^0-9]", "", phone)
        if clean.startswith("0"):
            clean = "212" + clean[1:]
        return clean

    def find_customer_by_phone(self, phone: str) -> Optional[Dict[str, Any]]:
        normalized = self.normalize_phone(phone)
        return self.data["customers"].get(normalized)

    def create_customer_profile(
        self,
        phone: str,
        name: str | None = None,
        email: str | None = None,
    ) -> Dict[str, Any]:
        normalized = self.normalize_phone(phone)
        profile = self.data["customers"].setdefault(normalized, {
            "name": name or "Client",
            "email": email,
            "phone": normalized,
            "history": [],
        })
        if name:
            profile["name"] = name
        if email:
            profile["email"] = email
        self._save()
        return profile

    def add_reservation(self, phone: str, reservation: Dict[str, str]) -> Dict[str, Any]:
        profile = self.create_customer_profile(phone)
        profile["history"].append(reservation)
        self._save()
        return profile

    def get_history(self, phone: str) -> List[Dict[str, str]]:
        profile = self.find_customer_by_phone(phone)
        return profile.get("history", []) if profile else []

    def list_restaurants(self) -> List[str]:
        return self.data.get("restaurants", self.DEFAULT_RESTAURANTS)
