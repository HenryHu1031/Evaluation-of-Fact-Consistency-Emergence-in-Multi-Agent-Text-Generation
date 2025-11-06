# Evaluation of Fact Consistency Emergence in Multi-Agent Text Generation

本项目集成 GAIR-NLP/FacTool 作为事实核查后端，评估单智能体与多智能体（两类拓扑）文本生成的事实一致性与“错误放大”。

## 当前状态
- 已集成：
  - `factool/`（kbqa、math、scientific、med_doc_qa 等管线）
  - `src/eval/fact_checker.py`：封装 `FactoolKBQAFactChecker`（kbqa 在线检索）
  - LLM 客户端：`src/llms/*`（OpenAI、Anthropic、Mock）
  - MAS 拓扑：`src/mas/topologies.py`（流水线、并行整合）、`src/mas/agents.py`
  - 数据示例：`src/data/knowledge_qa.jsonl`
- 待恢复/新增：
  - 入口脚本 `scripts/run_kbqa_single.py`、`scripts/run_kbqa_mas.py`（当前 scripts 目录为空）
  - `requirements.txt` 与 `.env.example`

## 项目结构（简）
```
factool/            # FacTool 源码（kbqa/knowledge_qa、scientific 等）
src/
  config.py         # 读取 .env（dotenv）
  eval/
    fact_checker.py # 封装 Factool 的 kbqa 调用
  llms/             # OpenAI/Anthropic/Mock 客户端
  mas/              # 拓扑与 Agent 封装
  data/
    knowledge_qa.jsonl
scripts/            # （待补）单体与 MAS 评测入口
```

## 依赖与密钥管理
1) 建议使用 `.env`（已在 `.gitignore` 忽略）存放密钥：
```
OPENAI_API_KEY=your_openai_key
SERPER_API_KEY=your_serper_key
SCRAPER_API_KEY=your_scraper_key   # 仅 scientific 需要
ANTHROPIC_API_KEY=
LLM_TIMEOUT_SECONDS=60
```
2) 安装依赖（建议后续补充 requirements.txt 固定版本）：
```
pip install openai anthropic httpx aiohttp pyyaml tqdm scholarly pydantic pydantic-settings python-dotenv
```

## 运行（临时指引，待入口脚本恢复）
在入口脚本恢复前，可通过交互式方式调用：
```python
from src.eval.fact_checker import FactoolKBQAFactChecker
checker = FactoolKBQAFactChecker(model_name="gpt-3.5-turbo")
prompt = "Which country has the maximum number of nuclear power plants?"
response = "The United States has the highest number of nuclear power plants."
out = checker.check(prompt, response)
print(out)
```

若需评测 MAS：用 `src/mas/topologies.py` 构造拓扑，先生成响应文本，再调用上面的 `checker.check`。

## 注意事项 / 已发现问题
- scripts 目录为空：需恢复 `run_kbqa_single.py` 与 `run_kbqa_mas.py`，便于一键评测。
- 环境变量名必须为标准名：`SERPER_API_KEY`、`SCRAPER_API_KEY`，避免误将真实 Key 写入 env 名字段。
- scientific 管道需要 `SCRAPER_API_KEY`（Google Scholar 代理）。仅做 kbqa 可不配置。

## 待办
- 恢复入口脚本（单体/MAS）并提供小样本命令行。
- 提交 `requirements.txt` 与 `.env.example`（示例占位，不含真实 Key）。
- 增加错误类型分布与显著性检验的汇总脚本（可选）。

## 许可
研究用途。

