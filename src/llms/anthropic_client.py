from typing import Dict, Any, Optional
from .base import LLMClient
from src.config import settings

try:
	import anthropic
	exists_anthropic = True
except Exception:
	exists_anthropic = False

class AnthropicClient(LLMClient):
	def __init__(self, model: str = "claude-3-5-sonnet-20240620") -> None:
		self._model = model
		self._client = anthropic.Anthropic(api_key=settings.anthropic_api_key) if exists_anthropic else None

	def name(self) -> str:
		return f"anthropic:{self._model}"

	def generate(self, prompt: str, *, temperature: float = 0.7, max_tokens: int = 800, system: Optional[str] = None, extra: Optional[Dict[str, Any]] = None) -> str:
		if not settings.anthropic_api_key or not self._client:
			raise RuntimeError("ANTHROPIC_API_KEY 未配置或 anthropic 库不可用")
		msgs = []
		if system:
			msgs.append({"role": "system", "content": system})
		msgs.append({"role": "user", "content": prompt})
		message = self._client.messages.create(
			model=self._model,
			max_tokens=max_tokens,
			temperature=temperature,
			messages=msgs,
		)
		return "".join([b.text for b in message.content if getattr(b, "type", "") == "text"])

