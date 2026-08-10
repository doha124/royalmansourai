from __future__ import annotations
from pathlib import Path
import json
from typing import Dict, List


class MemoryAgent:
    def __init__(self, storage_path: str | Path | None = None):
        self.storage_path = Path(storage_path) if storage_path else None
        self.sessions: Dict[str, List[Dict[str, str]]] = {}
        if self.storage_path:
            self._load()

    def _load(self) -> None:
        if self.storage_path.exists():
            try:
                with open(self.storage_path, "r", encoding="utf-8") as handle:
                    self.sessions = json.load(handle)
            except (json.JSONDecodeError, OSError):
                self.sessions = {}

    def _save(self) -> None:
        if not self.storage_path:
            return
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.storage_path, "w", encoding="utf-8") as handle:
            json.dump(self.sessions, handle, ensure_ascii=False, indent=2)

    def get_context(self, session_id: str, limit: int = 10) -> List[Dict[str, str]]:
        return self.sessions.get(session_id, [])[-limit:]

    def append_message(self, session_id: str, role: str, content: str) -> None:
        session = self.sessions.setdefault(session_id, [])
        session.append({"role": role, "content": content})
        self._save()

    def build_context_text(self, session_id: str, max_turns: int = 6) -> str:
        messages = self.get_context(session_id, limit=max_turns * 2)
        lines = []
        for message in messages:
            role = message["role"]
            prefix = "Utilisateur" if role == "user" else "Assistant"
            lines.append(f"{prefix} : {message['content']}")
        return "\n".join(lines)
