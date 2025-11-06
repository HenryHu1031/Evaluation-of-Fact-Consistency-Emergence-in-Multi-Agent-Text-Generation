from typing import List, Dict, Any, Optional
import json
import os

# FACTOOL 集成
from factool.factool import Factool
from factool.utils.openai_wrapper import OpenAIChat


class FactChecker:
	def check(self, text: str, knowledge: List[Dict[str, Any]]) -> Dict[str, Any]:
		raise NotImplementedError


class SimpleStringMatchFactChecker(FactChecker):
	def check(self, text: str, knowledge: List[Dict[str, Any]]) -> Dict[str, Any]:
		errors = []
		matched = 0
		for item in knowledge:
			phrase = item.get("phrase")
			is_true = bool(item.get("is_true", True))
			if not phrase:
				continue
			if phrase in text:
				matched += 1
				if not is_true:
					errors.append({"phrase": phrase, "reason": "matches known-false phrase"})
		return {"matched": matched, "errors": errors, "error_count": len(errors)}


def load_knowledge_base(path: str) -> List[Dict[str, Any]]:
	if not os.path.exists(path):
		raise FileNotFoundError(path)
	with open(path, "r", encoding="utf-8") as f:
		return json.load(f)


class FactoolKBQAFactChecker:
	"""
	使用 FACTOOL 的 knowledge_qa 管道进行事实核查。
	- 需要 OPENAI_API_KEY（或兼容本地 API）与可选 SERPER_API_KEY。
	- check(prompt, response, ...) 返回主张级与响应级结果摘要。
	"""

	def __init__(self, model_name: str = "gpt-3.5-turbo") -> None:
		self.foundation_model = OpenAIChat(model_name=model_name)
		self.factool = Factool(self.foundation_model)

	def check(self, prompt: str, response: str, search_type: str = "online",
	          data_link: Optional[str] = None, embedding_link: Optional[str] = None) -> Dict[str, Any]:
		inputs = [{
			"category": "kbqa",
			"prompt": prompt,
			"response": response,
			"search_type": search_type,
		}]
		if search_type == "local":
			if data_link is not None:
				inputs[0]["data_link"] = data_link
			if embedding_link is not None:
				inputs[0]["embedding_link"] = embedding_link

		out = self.factool.run(inputs)
		detail = out.get("detailed_information", [{}])[0]

		claim_items = detail.get("claim_level_factuality", []) or []
		claim_labels = []
		for c in claim_items:
			if isinstance(c, dict):
				factual = bool(c.get("factuality", False))
				claim_labels.append({
					"factuality": factual,
					"error": c.get("error", None),
					"generated": {
						"title": c.get("generated_paper_title"),
						"author": c.get("generated_paper_author(s)") or c.get("generated_paper_author"),
						"year": c.get("generated_paper_pub_year"),
					}
				})
			else:
				claim_labels.append({"factuality": False})

		resp_label = bool(detail.get("response_level_factuality", False))
		error_count = sum(1 for x in claim_labels if not x.get("factuality", False))

		return {
			"response_level_factuality": resp_label,
			"claim_level_factuality": claim_labels,
			"error_count": error_count,
			"raw": detail,
		}


