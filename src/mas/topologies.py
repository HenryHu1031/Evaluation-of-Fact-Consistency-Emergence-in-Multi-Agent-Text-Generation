from typing import List, Optional
from src.mas.agents import Agent

class PipelineMAS:
	def __init__(self, agents: List[Agent]) -> None:
		if len(agents) < 2:
			raise ValueError("流水线至少需要 2 个智能体")
		self.agents = agents

	def run(self, system: Optional[str], initial_text: str) -> List[str]:
		texts: List[str] = []
		current = initial_text
		for agent in self.agents:
			current = agent.act(system, current)
			texts.append(current)
		return texts

class ParallelComposeMAS:
	def __init__(self, segment_agents: List[Agent], integrator: Agent) -> None:
		if not segment_agents:
			raise ValueError("并行需要至少 1 个分段智能体")
		self.segment_agents = segment_agents
		self.integrator = integrator

	def run(self, system: Optional[str], segment_prompts: List[str]) -> List[str]:
		segments = [a.act(system, p) for a, p in zip(self.segment_agents, segment_prompts)]
		joined = "\n\n".join(segments)
		final = self.integrator.act(system, joined)
		return segments + [final]

