"""Minimal ollama stub."""
from __future__ import annotations

from typing import Any, Dict, List


class Client:
    """Fake Ollama client."""

    def __init__(self, host: str = "localhost:11434") -> None:
        self.host = host

    def chat(self, model: str, messages: List[Dict[str, str]]) -> Dict[str, Any]:
        return {"message": {"role": "assistant", "content": "{}"}}
