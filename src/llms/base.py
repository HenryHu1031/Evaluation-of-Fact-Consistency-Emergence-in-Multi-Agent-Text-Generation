from abc import ABC, abstractmethod
from typing import Dict, Any, Optional

class LLMClient(ABC):
	@abstractmethod
	def generate(self, prompt: str, *, temperature: float = 0.7, max_tokens: int = 800, system: Optional[str] = None, extra: Optional[Dict[str, Any]] = None) -> str:
		pass

	@abstractmethod
	def name(self) -> str:
		pass

