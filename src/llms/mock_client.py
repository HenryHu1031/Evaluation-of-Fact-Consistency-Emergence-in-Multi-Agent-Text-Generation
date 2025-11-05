from typing import Dict, Any, Optional
from .base import LLMClient

class MockClient(LLMClient):
	def __init__(self, name_tag: str = "mock") -> None:
		self._name = f"mock:{name_tag}"

	def name(self) -> str:
		return self._name

	def generate(self, prompt: str, *, temperature: float = 0.7, max_tokens: int = 800, system: Optional[str] = None, extra: Optional[Dict[str, Any]] = None) -> str:
		return f"[MOCK OUTPUT] system={system or ''}\nPROMPT:\n{prompt[:800]}\n..."
