from typing import List, Dict, Any
import json
import os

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
