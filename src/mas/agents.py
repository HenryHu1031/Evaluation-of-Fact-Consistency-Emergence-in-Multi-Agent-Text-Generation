from typing import Optional
from src.llms.base import LLMClient

class Agent:
	def __init__(self, client: LLMClient, name: Optional[str] = None) -> None:
		self.client = client
		self._name = name or client.name()

	@property
	def name(self) -> str:
		return self._name

	def act(self, system: Optional[str], prompt: str) -> str:
		return self.client.generate(prompt, system=system)

