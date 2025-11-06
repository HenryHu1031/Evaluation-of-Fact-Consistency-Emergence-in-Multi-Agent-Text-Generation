import argparse
import json
from typing import Dict, Any
import os
import sys

# 确保可以作为脚本直接运行：把项目根目录加入 sys.path
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
	sys.path.insert(0, ROOT)

from src.llms.openai_client import OpenAIClient
from src.llms.anthropic_client import AnthropicClient
from src.llms.mock_client import MockClient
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
	parser.add_argument("--model", type=str, default="mock")
	parser.add_argument("--data", type=str, default="src/data/knowledge_qa.jsonl")
	parser.add_argument("--factool_model", type=str, default="gpt-3.5-turbo", help="FACTOOL基础模型（用于工具增强/判断）")
	parser.add_argument("--limit", type=int, default=0, help="仅评测前N条（0表示全量）")
	args = parser.parse_args()

	client = get_client(args.model)
	checker = FactoolKBQAFactChecker(model_name=args.factool_model)

	total = 0
	error_claims = 0
	resp_correct = 0

	with open(args.data, "r", encoding="utf-8") as f:
		for line in f:
			obj: Dict[str, Any] = json.loads(line)
			prompt = obj.get("prompt", "")
			gen_resp = client.generate(prompt)
			res = checker.check(prompt, gen_resp)

			total += 1
			error_claims += res.get("error_count", 0)
			resp_correct += 1 if res.get("response_level_factuality", False) else 0

			print(f"#{total} model={client.name()} resp_fact={res['response_level_factuality']} claims_err={res['error_count']}")

			if args.limit and total >= args.limit:
				break

	avg_claim_err = (error_claims / max(1, total))
	resp_acc = resp_correct / max(1, total)
	print(f"样本数={total}, 平均主张错误数/样本={avg_claim_err:.3f}, 响应级准确率={resp_acc:.3f}")


if __name__ == "__main__":
	main()


