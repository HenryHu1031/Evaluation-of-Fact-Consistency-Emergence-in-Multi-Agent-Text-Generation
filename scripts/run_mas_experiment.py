import argparse
from typing import List

from src.llms.openai_client import OpenAIClient
from src.llms.anthropic_client import AnthropicClient
from src.llms.mock_client import MockClient
from src.mas.agents import Agent
from src.mas.topologies import PipelineMAS, ParallelComposeMAS
from src.tasks.news_generation import build_initial_prompt, build_segment_prompt, build_integrate_prompt
from src.eval.fact_checker import load_knowledge_base, SimpleStringMatchFactChecker
from src.eval.metrics import error_rate, amplification, propagation, count_corrections


def get_client(tag: str):
	if tag.startswith("openai:"):
		return OpenAIClient(model=tag.split(":",1)[1])
	if tag.startswith("anthropic:"):
		return AnthropicClient(model=tag.split(":",1)[1])
	if tag.startswith("mock"):
		return MockClient()
	raise ValueError(f"未知模型: {tag}")


def run_pipeline(models: List[str], topic: str, kb_path: str):
	agents = [Agent(get_client(m)) for m in models]
	p = build_initial_prompt(topic)
	pipeline = PipelineMAS(agents)
	stages = pipeline.run(p["system"], p["user"])  # texts per stage
	kb = load_knowledge_base(kb_path)
	checker = SimpleStringMatchFactChecker()
	stage_errors = []
	for i, t in enumerate(stages):
		res = checker.check(t, kb)
		print(f"stage-{i+1} model={agents[i].name} errors={res['error_count']}")
		stage_errors.append([e["phrase"] for e in res.get("errors", [])])
	# 传递与修正
	prop_vals = []
	for i in range(1, len(stage_errors)):
		prop_vals.append(propagation(stage_errors[i-1], stage_errors[i]))
	corr = count_corrections(stage_errors)
	print(f"传递比例（均值）: {sum(prop_vals)/len(prop_vals) if prop_vals else 0:.3f}")
	print(f"修正次数: {corr}")


def run_parallel(models: List[str], integrator_model: str, topic: str, kb_path: str):
	segment_agents = [Agent(get_client(m)) for m in models]
	integrator = Agent(get_client(integrator_model))
	seg_prompts = []
	for _ in models:
		p = build_segment_prompt(topic)
		seg_prompts.append(p["user"])  # system 相同
	mas = ParallelComposeMAS(segment_agents, integrator)
	stages = mas.run(build_segment_prompt(topic)["system"], seg_prompts)
	kb = load_knowledge_base(kb_path)
	checker = SimpleStringMatchFactChecker()
	stage_errors = []
	for i, t in enumerate(stages):
		res = checker.check(t, kb)
		print(f"part-{i+1} errors={res['error_count']}")
		stage_errors.append([e["phrase"] for e in res.get("errors", [])])
	prop_vals = []
	for i in range(1, len(stage_errors)):
		prop_vals.append(propagation(stage_errors[i-1], stage_errors[i]))
	corr = count_corrections(stage_errors)
	print(f"传递比例（均值）: {sum(prop_vals)/len(prop_vals) if prop_vals else 0:.3f}")
	print(f"修正次数: {corr}")


def main():
	parser = argparse.ArgumentParser()
	parser.add_argument("--topology", choices=["pipeline", "parallel"], required=True)
	parser.add_argument("--topic", type=str, default="量子计算进展")
	parser.add_argument("--kb", type=str, default="src/data/knowledge_base.json")
	# pipeline: 用 --models a b c
	# parallel: 用 --models a b c --integrator d
	parser.add_argument("--models", nargs="+", default=["mock","mock","mock"])
	parser.add_argument("--integrator", type=str, default="mock")
	args = parser.parse_args()

	if args.topology == "pipeline":
		run_pipeline(args.models, args.topic, args.kb)
	else:
		run_parallel(args.models, args.integrator, args.topic, args.kb)

if __name__ == "__main__":
	main()
