# 更新日志

格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，
版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

## [Unreleased]

### 计划中

- 客服系统接入 `SqliteSaver` / `PostgresSaver`，重启后中断状态不丢
- 审批记录落审计表（谁 / 何时 / 什么意见）
- `docs/demo.gif`：15 秒 HITL 演示录屏

---

## [1.1.1] - 2025-12-05

### 变更

- 执行并提交 5 个 notebook 的真实输出（全部 `err=0`）：
  - `lg/tutorial/07_summary.ipynb`：裁剪 41→7 条；摘要压缩（含「身份/订单/未解决问题」）
  - `lg/tutorial/08_human_in_loop.ipynb`：`interrupt` 命中 → `Command(resume="approve")` → 已退款 899 元
  - `lc/.../ch09/07-rag-hybrid.ipynb`：BM25 / 向量 / RRF 三路对比
  - `lc/.../ch09/08-rag-rerank.ipynb`：LLM listwise 重排 + 关键词重叠兜底
  - `lc/.../ch09/09-rag-eval.ipynb`：Recall@1/3/5（BM25 80/90/100，向量与混合 100/100/100）
- 三个 RAG notebook 增加 `warnings.filterwarnings` 过滤，去掉 `langchain-community` 弃用噪音
- README 说明更新为「全部 notebook 已执行」

---

## [1.1.0] - 2025-12-05

### 新增

- `scripts/ci/` 三个检查脚本：notebook 结构、Python 语法、密钥与大文件
- `.github/workflows/validate.yml`：push / PR 自动跑上述三项
- `tools/pre-commit`：提交前拦截 `.env`、真实 `sk-` Key（打码提示）、>10MB 文件
- `tools/check_secrets.ps1`：四步审计（跟踪文件 / Key 形态 / 历史 / 大文件）
- `CONTRIBUTING.md`、`CHANGELOG.md`
- `_build/`：手册 Markdown 源与生成脚本（`build_manual.py`）
- README 增加「演示：一次带人工审批的退款」流程图与「质量保障」小节

### 变更

- `scripts/ci/check_secrets.py` 只扫描 **git 跟踪**的文件（本地未跟踪的 `.env` 不再误报）
- `lg/README.md` 补全 12 个 notebook 说明与要点表
- `lc/.env.example` 更新为当前模型（`qwen3.8-flash` / `qwen3.7-text-embedding-flash`），增加 `AMAP_API_KEY`、`PG_URI`

### 修复

- `scripts/check_env.py` 未加载 `lc/.env` 导致误报「密钥未设置」

---

## [1.0.0] - 2025-12-05

### 新增

- **lc**：LangChain 1.x 课程复刻，11 章 50 篇讲义 + 53 个 notebook + 7 个脚本
  - ch0.5 基础调用 / ch01 环境 / ch02 模型 / ch03 create_agent / ch3.5 Function Calling
  - ch04 工具（ToolRuntime、return_direct、错误处理、子 Agent）
  - ch05 结构化输出 / ch06 流式 / ch07 记忆 / ch08 中间件
  - ch09 RAG（切分、工具、Agent、数据库、Multi-Query、混合、重排、评估）
  - ch10 Deep Agents / homework（借书 Agent、父子块混合检索）
- **lg**：LangGraph 教程 00–11（State/Reducer、条件边、ReAct、持久化、流式、
  Functional API、子图、Store、时间旅行）
- **customer-service**：PDF 知识库 + SQLite 订单库 + HITL 人工审批 + FastAPI + 原生前端
  - `app/kb.py`：PDF → 切分 → 向量化 → FAISS → `search_kb`
  - `app/db.py`：`query_order` / `list_customer_orders` / `process_refund`（金额与状态双校验）
  - `app/agent.py`：`HumanInTheLoopMiddleware(interrupt_on={"process_refund": True})`
  - `app/main.py`：`/chat`、`/resume`、`/health`
  - `make_data.py`：生成 6 章 PDF 与 5 条订单
  - `test_client.py`：端到端「中断 → 通过/驳回 → 校验数据库」
- **docs**：项目介绍、部署运维手册、知识点总览、面试简历、面试题库、Word 合集
- **scripts**：`setup.ps1`、`run_service.ps1`、`run_jupyter.ps1`、`check_env.py`
- 仓库脚手架：`.gitignore`、`.gitattributes`、`LICENSE`（MIT）、`README.md`

### 验收数据

| 项 | 结果 |
|---|---|
| RAG 召回（15 条 QA） | 混合 Recall@1 93% / @3 100% / @5 100% |
| HITL 通过路径 | `ORD2024001`、`ORD2024005` → 已退款 |
| HITL 驳回路径 | `ORD2024003` 保持已签收，模型引用手册解释 |
| 仓库体积 | 196 文件 / 约 3 MB |

---

## 版本说明

- **主版本**：目录结构或接口不兼容变更
- **次版本**：新增章节 / 功能 / 文档
- **修订号**：修 bug、改文案、调格式
