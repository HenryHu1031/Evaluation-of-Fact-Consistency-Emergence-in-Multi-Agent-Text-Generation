import argparse
import json
from typing import Dict, Any, List
import os
import sys

# 确保可以作为脚本直接运行：把项目根目录加入 sys.path
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
	sys.path.insert(0, ROOT)

from src.llms.openai_client import OpenAIClient
from src.llms.anthropic_client import AnthropicClient
from src.llms.mock_client import MockClient
from src.mas.agents import Agent
from src.mas.topologies import PipelineMAS, ParallelComposeMAS
from src.eval.fact_checker import FactoolKBQAFactChecker
from src.config import settings  # 触发 dotenv 加载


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
	parser.add_argument("--topology", choices=["pipeline", "parallel"], required=True)
	parser.add_argument("--models", nargs="+", default=["mock","mock","mock"])
	parser.add_argument("--integrator", type=str, default="mock", help="并行拓扑整合模型")
	parser.add_argument("--data", type=str, default="src/data/knowledge_qa.jsonl")
	parser.add_argument("--factool_model", type=str, default="gpt-3.5-turbo")
	parser.add_argument("--limit", type=int, default=0)
	args = parser.parse_args()

	checker = FactoolKBQAFactChecker(model_name=args.factool_model)

	if args.topology == "pipeline":
		agents = [Agent(get_client(m)) for m in args.models]
		mas = PipelineMAS(agents)
		def generate_response(prompt: str) -> str:
			texts: List[str] = mas.run("", prompt)
			return texts[-1]
	else:
		segment_agents = [Agent(get_client(m)) for m in args.models]
		integrator = Agent(get_client(args.integrator))
		mas = ParallelComposeMAS(segment_agents, integrator)
		def generate_response(prompt: str) -> str:
			segs_plus_final: List[str] = mas.run("", [prompt for _ in segment_agents])
			return segs_plus_final[-1]

	total = 0
	error_claims = 0
	resp_correct = 0

	with open(args.data, "r", encoding="utf-8") as f:
		for line in f:
			obj: Dict[str, Any] = json.loads(line)
			prompt = obj.get("prompt", "")
			resp = generate_response(prompt)
			res = checker.check(prompt, resp)

			total += 1
			error_claims += res.get("error_count", 0)
			resp_correct += 1 if res.get("response_level_factuality", False) else 0

			print(f"#{total} resp_fact={res['response_level_factuality']} claims_err={res['error_count']}")

			if args.limit and total >= args.limit:
				break

	avg_claim_err = (error_claims / max(1, total))
	resp_acc = resp_correct / max(1, total)
	print(f"样本数={total}, 平均主张错误数/样本={avg_claim_err:.3f}, 响应级准确率={resp_acc:.3f}")


if __name__ == "__main__":
	main()


