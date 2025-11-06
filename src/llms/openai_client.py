from typing import Dict, Any, Optional
from .base import LLMClient
from src.config import settings

try:
	from openai import OpenAI
	exists_openai = True
except Exception:
	exists_openai = False

class OpenAIClient(LLMClient):
	def __init__(self, model: str = "gpt-4o") -> None:
		self._model = model
		self._client = OpenAI(api_key=settings.openai_api_key) if exists_openai else None

	def name(self) -> str:
		return f"openai:{self._model}"

	def generate(self, prompt: str, *, temperature: float = 0.7, max_tokens: int = 800, system: Optional[str] = None, extra: Optional[Dict[str, Any]] = None) -> str:
		if not settings.openai_api_key or not self._client:
			raise RuntimeError("OPENAI_API_KEY 未配置或 openai 库不可用")
		messages = []
		if system:
			messages.append({"role": "system", "content": system})
		messages.append({"role": "user", "content": prompt})
		resp = self._client.chat.completions.create(
			model=self._model,
			messages=messages,
			temperature=temperature,
			max_tokens=max_tokens,
		)
		return resp.choices[0].message.content or ""

