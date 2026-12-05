# LangChain / LangGraph 智能客服 Agent 工程

从零环境搭建到可运行产品的完整工程：**uv 管环境 → LangChain 造 Agent → LangGraph 管状态与中断 → FastAPI 变成产品**。

[![Python](https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![uv](https://img.shields.io/badge/managed%20by-uv-DE5FE9)](https://github.com/astral-sh/uv)
[![LangChain](https://img.shields.io/badge/langchain-1.5-1C3C3C)](https://python.langchain.com/)
[![LangGraph](https://img.shields.io/badge/langgraph-1.x-FF6B6B)](https://langchain-ai.github.io/langgraph/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![validate](https://github.com/snowflake25258/AI-customer-service/actions/workflows/validate.yml/badge.svg)](https://github.com/snowflake25258/AI-customer-service/actions/workflows/validate.yml)

---

## 这个仓库有什么

| 模块 | 目录 | 说明 |
|---|---|---|
| 📚 课程复刻 | [`lc/`](lc/) | LangChain 1.x 全量知识点：11 章 50 篇讲义 + 47 个可执行 notebook + 7 个脚本 |
| 🕸️ 图编排教程 | [`lg/`](lg/) | LangGraph 主干：State/Reducer、条件边、ReAct、持久化、流式、子图、Store、时间旅行 |
| 🤖 客服 Agent | [`customer-service/`](customer-service/) | PDF 知识库 + 真实 SQLite 订单库 + **人工审批（HITL）** + FastAPI + 原生前端 |
| 📄 交付文档 | [`docs/`](docs/) | 项目介绍、部署运维手册、知识点总览、面试简历、75 题面试题库 |
| 🖼️ 截图 | [`screenshots/`](screenshots/) | 环境配置、运行结果、HITL 前端等过程记录 |

**核心亮点**

- **RAG 三件套**：父子块切分（`ParentDocumentRetriever`）+ BM25/向量混合检索（RRF）+ Multi-Query 查询改写；15 条 QA 实测 **Recall@1 93% / @3 100%**
- **真正的 HITL**：退款走 `HumanInTheLoopMiddleware` 中断 → 前端审批卡片人工填意见 → `Command(resume)` 恢复 → 数据库才变更
- **密钥不出工具**：`ToolRuntime` 注入 API Key / 服务地址，模型全程看不到
- **可复现环境**：`uv sync` 一条命令还原

---

## 一键脚本

```powershell
# 1) 环境准备（uv sync + 生成演示数据 + 自检）
.\scripts\setup.ps1

# 2) 启动客服 Agent
.\scripts\run_service.ps1        # http://127.0.0.1:8123

# 3) 打开课程 notebook
.\scripts\run_jupyter.ps1
```

`scripts/check_env.py` 会检查：依赖版本、`.env` 密钥、PDF/数据库、端口占用，全部 ✅ 才建议启动。

## 快速开始

### 1. 安装 uv 并准备环境

```powershell
# 安装 uv（Windows）
irm https://astral.sh/uv/install.ps1 | iex

# 拉取依赖（自动装 Python 3.13）
cd lc
uv sync
```

### 2. 配置密钥

```powershell
cd lc
Copy-Item .env.example .env
# 编辑 .env，填入：
#   DASHSCOPE_API_KEY=sk-xxxx
#   DASHSCOPE_MODEL=qwen3.8-flash
#   AMAP_API_KEY=xxxx        (可选，高德 Demo 用)
```

### 3. 跑课程 notebook

```powershell
cd lc
uv run jupyter lab
# 打开 tutorials/scripts/ 下任意 notebook
```

### 4. 跑客服 Agent

```powershell
cd customer-service
..\lc\.venv\Scripts\python.exe make_data.py          # 生成 PDF + SQLite（首次）
..\lc\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8123
# 浏览器打开 http://127.0.0.1:8123
```

对话示例：

```
你：我的订单 ORD2024002 还没收到，想退款 269 元
Agent：（调用 process_refund，触发中断）
前端：⚠️ 需要人工审批：退款操作
      工具 process_refund  参数 {order_id: ORD2024002, amount: 269}
      [ 请输入审批意见… ]      [✅ 通过并执行] [❌ 驳回]
你：核实物流停滞 5 天，同意退款
Agent：已帮您提交退款申请，1-3 个工作日原路退回…
       （数据库状态变为「已退款」）
```

---

## 目录结构

```
uv-homework/
├─ lc/                          # LangChain 课程工程
│  ├─ tutorials/
│  │  ├─ chapters/              # ch01–ch11，50 篇讲义
│  │  └─ scripts/               # ch0.5–ch09 + ch3.5-functioncall + homework
│  │     └─ ch09/               # 02-split-embed … 09-rag-eval（8 个）
│  ├─ 笔记/学习笔记_总览.md
│  ├─ pyproject.toml  uv.lock  .env.example
│  └─ .venv/（git 忽略）
├─ lg/                          # LangGraph 教程 00–11（12 个 notebook）
│  ├─ chapters/03-prompt-lcel/
│  └─ tutorial/00_quickstart … 11_time_travel
├─ customer-service/            # 客服 Agent 产品
│  ├─ app/{kb,db,agent,main}.py
│  ├─ app/static/index.html
│  ├─ data/{售后服务手册.pdf, orders.db}
│  └─ make_data.py  test_client.py
├─ scripts/                     # 一键脚本：setup / run_service / run_jupyter / check_env
├─ tools/                       # 环境清理辅助脚本
├─ docs/                        # 交付文档（含 Word 合集、作业说明）
└─ screenshots/
```

> `lg/tutorial/07_summary`、`08_human_in_loop` 与 `ch09/07-rag-hybrid`、`08-rag-rerank`、`09-rag-eval`
> 的代码已补齐，但**输出需联网后重新执行**（`jupyter nbconvert --execute`）。

---

## 技术栈

| 层 | 组件 |
|---|---|
| 环境 | uv 0.13.8 / Python 3.13.18 |
| 编排 | LangChain 1.5.0 · langchain-core 1.8.0 · langchain-openai 1.7.4 |
| 图 | LangGraph 1.x（StateGraph / checkpointer / interrupt） |
| 深度智能体 | deepagents 0.7.37 |
| 检索 | FAISS 1.16 · rank-bm25 · pypdf |
| 服务 | FastAPI 0.165.1 · uvicorn 0.55.0 |
| 数据 | SQLite（订单）· PostgreSQL 17.2（checkpoint 演示） |
| 模型 | 阿里云百炼 `qwen3.8-flash` / `qwen3.7-text-embedding-flash` |

---

## 文档

| 文档 | 内容 |
|---|---|
| [项目介绍](docs/01-项目介绍.md) | 架构、能力清单、量化指标 |
| [部署运维手册](docs/02-部署运维手册.md) | 环境、部署、数据库、20+ 故障排查、巡检清单 |
| [知识点总览](docs/03-知识点总览.md) | 13 个模块的知识地图 + 速记卡 |
| [面试简历](docs/04-面试简历.md) | STAR 简历条目、自我介绍、避坑 |
| [面试题库](docs/05-面试问题与答案.md) | 75 题 + 4 道手写题 |
| [交付文档合集.docx](docs/交付文档合集.docx) | 以上五份合并的 Word |

---

## 演示：一次带人工审批的退款

> 完整流程：用户申请退款 → Agent 调 `process_refund` → **中断** → 人工填意见 → 恢复 → 数据库变更

| 步骤 | 画面 |
|---|---|
| 1️⃣ 用户说「订单 ORD2024002 还没收到，想退款 269 元」 | 见下方左图上半部分 |
| 2️⃣ 前端弹出**审批卡片**（工具、参数、意见框、通过/驳回） | ![HITL 审批](screenshots/20-客服前端-HITL.png) |
| 3️⃣ 人工填写「核实物流停滞 5 天，同意全额退款」并点通过 | 见下方右图 |
| 4️⃣ Agent 恢复执行，数据库 `已发货 → 已退款` | ![审批后](screenshots/21-客服前端-审批后.png) |

**为什么这一步必须人工？** 退款是「不可逆 + 涉及资金」的操作，模型只能**发起**，不能**决定**。
代码见 [`customer-service/app/agent.py`](customer-service/app/agent.py)：

```python
middleware=[HumanInTheLoopMiddleware(interrupt_on={"process_refund": True})]
```

> 📹 想放 GIF：录一段 15 秒的「对话 → 审批 → 完成」，存为 `docs/demo.gif`，把上面第 2 步的图片替换成 GIF 即可。

---

## 截图

| | |
|---|---|
| ![HITL 审批](screenshots/20-客服前端-HITL.png) | ![审批后](screenshots/21-客服前端-审批后.png) |
| HITL 审批卡片（人工填意见） | 审批通过后的对话与退款结果 |
| ![多工具调用](screenshots/13-作业1-计算器多工具.png) | ![环境验证](screenshots/09-Key环境变量.png) |
| 多工具 Function Calling | API Key 环境变量配置（已打码） |

---

## 质量保障

```powershell
# 本地跑一遍（CI 也跑同样三条）
python scripts/ci/check_notebooks.py    # 67 个 notebook 结构
python scripts/ci/check_python.py       # 27 个 .py 语法
python scripts/ci/check_secrets.py      # 密钥 / 大文件
```

GitHub Actions 配置见 [`.github/workflows/validate.yml`](.github/workflows/validate.yml)，
每次 push 与 PR 自动执行上述三项检查。

提交前还有一道本地防线：`.git/hooks/pre-commit`（源文件在 `tools/pre-commit`）会拦截
`.env`、真实 `sk-` Key（打码提示）与超过 10MB 的文件。

---

## 免责声明

- 所有 API Key 通过 `.env` 注入，仓库内**不含任何真实密钥**；`.env` 已在 `.gitignore` 中排除。
- `customer-service` 为教学演示，退款逻辑仅修改本地 SQLite，未接入真实支付。
- 模型输出可能存在幻觉，生产使用请配合评估、限流与人工审核。

## License

[MIT](LICENSE)
