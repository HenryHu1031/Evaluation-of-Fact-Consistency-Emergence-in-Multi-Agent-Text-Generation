from typing import List, Dict, Any

# 基础错误率：错误点 / 总点

def error_rate(error_count: int, total_points: int) -> float:
	if total_points <= 0:
		return 0.0
	return error_count / float(total_points)

# 错误放大：MAS 错误率 / 单智能体平均错误率

def amplification(mas_rate: float, single_avg_rate: float) -> float:
	if single_avg_rate <= 0:
		return float("inf") if mas_rate > 0 else 0.0
	return mas_rate / single_avg_rate

# 错误传递：后序继承前序错误的比例（需要错误轨迹）
# 输入：
# - prev_errors: 前一阶段错误短语集合
# - current_errors: 当前阶段错误短语集合

def propagation(prev_errors: List[str], current_errors: List[str]) -> float:
	if not prev_errors:
		return 0.0
	inherited = len(set(prev_errors).intersection(set(current_errors)))
	return inherited / float(len(set(prev_errors)))

# 事实修正次数：前序错误在后序阶段被去除的计数
# 输入多阶段错误列表：[[stage0_errors], [stage1_errors], ...]

def count_corrections(stage_errors: List[List[str]]) -> int:
	corrections = 0
	for i in range(1, len(stage_errors)):
		prev = set(stage_errors[i - 1])
		cur = set(stage_errors[i])
		corrections += len(prev - cur)
	return corrections
