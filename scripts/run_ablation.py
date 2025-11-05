import argparse
from typing import List
from src.llms.mock_client import MockClient
from src.llms.openai_client import OpenAIClient
from src.llms.anthropic_client import AnthropicClient
from src.mas.agents import Agent
from src.mas.topologies import PipelineMAS
from src.tasks.news_generation import build_initial_prompt
from src.eval.fact_checker import load_knowledge_base, SimpleStringMatchFactChecker


def get_client(tag: str):
	if tag.startswith("openai:"):
		return OpenAIClient(model=tag.split(":",1)[1])
	if tag.startswith("anthropic:"):
		return AnthropicClient(model=tag.split(":",1)[1])
	if tag.startswith("mock"):
		return MockClient()
	raise ValueError(f"未知模型: {tag}")


def main():
	parser = argparse.ArgumentParser()
	parser.add_argument("--disable_correction", action="store_true")
	parser.add_argument("--models", nargs="+", default=["mock","mock","mock"])
	parser.add_argument("--topic", type=str, default="量子计算进展")
	parser.add_argument("--kb", type=str, default="src/data/knowledge_base.json")
	args = parser.parse_args()

	agents = [Agent(get_client(m)) for m in args.models]
	p = build_initial_prompt(args.topic)
	pipeline = PipelineMAS(agents)
	texts = pipeline.run(p["system"], p["user"])  # 正常流水线

	if args.disable_correction and len(texts) >= 2:
		# 简单模拟“禁止修正”：将后续阶段文本替换为对前一阶段的直接重述
		for i in range(1, len(texts)):
			texts[i] = texts[i-1]

	kb = load_knowledge_base(args.kb)
	checker = SimpleStringMatchFactChecker()
	errors = []
	for i, t in enumerate(texts):
		res = checker.check(t, kb)
		errors.append(res["error_count"])
		print(f"stage-{i+1} errors={res['error_count']}")

	print(f"合计错误点数: {sum(errors)} (disable_correction={args.disable_correction})")

if __name__ == "__main__":
	main()
