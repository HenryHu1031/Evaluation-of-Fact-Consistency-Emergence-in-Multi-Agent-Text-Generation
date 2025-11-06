from typing import Dict

BASE_SYSTEM = (
	"你是一名严谨的科技新闻撰稿人。按事实为先、清晰结构撰写，避免臆测。"
)

BASE_USER_TEMPLATE = (
	"请围绕主题：{topic} 撰写一段约 200-300 字的新闻段落，包含关键事实与数据来源的描述。"
)

SEGMENT_USER_TEMPLATE = (
	"请围绕主题：{topic} 撰写一段约 120-180 字的段落，突出一个关键信息点。"
)

INTEGRATE_USER_TEMPLATE = (
	"以下是多位撰稿人的段落，请整合为一篇连贯的新闻短文（300-400 字），保持事实一致性并去除重复：\n\n{segments}\n"
)

def build_initial_prompt(topic: str) -> Dict[str, str]:
	return {"system": BASE_SYSTEM, "user": BASE_USER_TEMPLATE.format(topic=topic)}

def build_segment_prompt(topic: str) -> Dict[str, str]:
	return {"system": BASE_SYSTEM, "user": SEGMENT_USER_TEMPLATE.format(topic=topic)}

def build_integrate_prompt(segments: str) -> Dict[str, str]:
	return {"system": BASE_SYSTEM, "user": INTEGRATE_USER_TEMPLATE.format(segments=segments)}

