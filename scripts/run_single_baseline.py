import argparse
import os
from typing import List

from src.llms.openai_client import OpenAIClient
from src.llms.anthropic_client import AnthropicClient
from src.llms.mock_client import MockClient
from src.tasks.news_generation import build_initial_prompt
from src.eval.fact_checker import load_knowledge_base, SimpleStringMatchFactChecker
from src.eval.metrics import error_rate


def get_client(model: str):
	if model.startswith("openai:"):
		return OpenAIClient(model=model.split(":",1)[1])
	if model.startswith("anthropic:"):
		return AnthropicClient(model=model.split(":",1)[1])
	if model.startswith("mock"):
		return MockClient()
	raise ValueError(f"未知模型: {model}")


def main():
	parser = argparse.ArgumentParser()
	parser.add_argument("--model", type=str, default="mock")
	parser.add_argument("--num_texts", type=int, default=5)
	parser.add_argument("--topic", type=str, default="量子计算进展")
	parser.add_argument("--kb", type=str, default="src/data/knowledge_base.json")
	args = parser.parse_args()

	client = get_client(args.model)
	checker = SimpleStringMatchFactChecker()
	kb = load_knowledge_base(args.kb)

	errors: List[int] = []
	for i in range(args.num_texts):
		p = build_initial_prompt(args.topic)
		text = client.generate(p["user"], system=p["system"]) 
		res = checker.check(text, kb)
		errors.append(res["error_count"])
		print(f"#{i+1} {client.name()} errors={res['error_count']}")

	avg_error = sum(errors) / max(1, len(errors))
	print(f"平均错误点数: {avg_error:.2f}")

if __name__ == "__main__":
	main()
