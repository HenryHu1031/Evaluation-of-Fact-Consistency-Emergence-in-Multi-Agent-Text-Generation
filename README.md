# Evaluation of Fact Consistency Emergence in Multi-Agent Text Generation

本项目用于搭建多智能体文本生成的“事实一致性”实验技术栈，支持：
- 单智能体基线评测
- 多智能体（MAS）两类拓扑（流水线式、并行式）
- 事实核查接口（可外接 FactCheckGPT 等）
- 一致性量化指标（错误传递/放大/事实修正）

## 快速开始

1) 安装依赖
```bash
python -m venv .venv
. .venv/Scripts/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2) 配置环境变量
复制 `.env.example` 为 `.env` 并填入可用的 API 密钥（任填其一即可运行对应模型，亦支持 mock）。

3) 运行示例
```bash
# 单智能体基线
python scripts/run_single_baseline.py --model openai:gpt-4o --num_texts 10 --topic "量子计算进展"

# 多智能体（流水线/并行）
python scripts/run_mas_experiment.py --topology pipeline --topic "量子计算进展"
python scripts/run_mas_experiment.py --topology parallel --topic "量子计算进展"

# 消融实验
python scripts/run_ablation.py --disable_correction --topology pipeline --topic "量子计算进展"
```

## 目录结构
```
src/
  config.py
  llms/
    base.py
    openai_client.py
    anthropic_client.py
    mock_client.py
  tasks/
    news_generation.py
  mas/
    agents.py
    topologies.py
  eval/
    fact_checker.py
    metrics.py
  data/
    knowledge_base.json
scripts/
  run_single_baseline.py
  run_mas_experiment.py
  run_ablation.py
```

## 环境变量
- OPENAI_API_KEY
- ANTHROPIC_API_KEY
- HTTP_PROXY / HTTPS_PROXY（可选）
- LLM_TIMEOUT_SECONDS（可选，默认 60）

## 事实核查
默认提供可替换式接口 `eval/fact_checker.py`：
- `SimpleStringMatchFactChecker`：基于知识库的简单匹配（示例）
- 可适配 `FactCheckGPT` 或自研校验器

## 指标
- 错误率：每篇错误知识点数/总知识点数
- 错误放大：MAS 错误率 / 单智能体平均错误率
- 错误传递：后续智能体继承前序错误比例
- 事实修正：智能体修正前序错误的次数

## 许可
研究用途。
