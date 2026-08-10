from __future__ import annotations
from typing import Any, Dict, Optional


class MemoryManager:
    """Abstraction de gestion de la mémoire conversationnelle."""

    def load_session_context(self, session_id: str) -> str:
        raise NotImplementedError

    def append_message(self, session_id: str, role: str, message: str) -> None:
        raise NotImplementedError

    def save_long_term(self, session_id: str, data: Dict[str, Any]) -> None:
        raise NotImplementedError

    def load_profile(self, session_id: str) -> Optional[Dict[str, Any]]:
        raise NotImplementedError
