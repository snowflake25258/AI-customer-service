# 第七部分　附录

## 附录 A　命令速查

### A.1 环境

```powershell
uv --version                          # 检查 uv
uv python install 3.13                # 装 Python
uv python list                        # 已装版本
cd D:\uv-homework\lc; uv sync         # 还原依赖
uv pip install <包名>                 # 装临时依赖
```

### A.2 运行

```powershell
# Jupyter
cd D:\uv-homework\lc
.\.venv\Scripts\python.exe -m jupyter lab

# 命令行脚本
.\.venv\Scripts\python.exe .\tutorials\scripts\ch3.5-functioncall\06_calculator.py

# 客服服务
cd D:\uv-homework\customer-service
D:\uv-homework\lc\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8123

# 测试
D:\uv-homework\lc\.venv\Scripts\python.exe test_client.py

# 环境自检
D:\uv-homework\lc\.venv\Scripts\python.exe D:\uv-homework\scripts\check_env.py
```

### A.3 数据

```powershell
# 查看订单
D:\uv-homework\lc\.venv\Scripts\python.exe -c "import sqlite3;[print(r) for r in sqlite3.connect(r'D:\uv-homework\customer-service\data\orders.db').execute('select order_id,product,status from orders')]"

# 备份
Copy-Item data\orders.db "data\orders_$(Get-Date -Format yyyyMMdd).db"

# 重置
D:\uv-homework\lc\.venv\Scripts\python.exe make_data.py
```

### A.4 PostgreSQL

```powershell
D:\pg\pgsql\bin\pg_ctl.exe -D D:\pg\data -o "-p 5433" -l D:\pg\postgres.log start
D:\pg\pgsql\bin\pg_ctl.exe -D D:\pg\data stop
D:\pg\pgsql\bin\psql.exe -p 5433 -U postgres -h 127.0.0.1 -c "select count(*) from checkpoints;"
```

### A.5 Git

```powershell
cd D:\uv-homework
git status
git add -A
git commit -m "说明"
git remote add origin https://github.com/用户名/仓库名.git
git push -u origin main
```

---

## 附录 B　文件清单（关键文件）

| 路径 | 作用 |
|---|---|
| `lc/.env` | 密钥（**不入库**） |
| `lc/.env.example` | 密钥模板 |
| `lc/pyproject.toml` | 依赖声明（教师原始） |
| `lc/uv.lock` | 版本锁定 |
| `lc/tutorials/chapters/` | 11 章 50 篇讲义 |
| `lc/tutorials/scripts/` | 13 组 notebook 与脚本 |
| `lc/tutorials/scripts/homework/` | 两次作业（借书 Agent、父子块混合检索） |
| `lg/tutorial/00–11` | LangGraph 教程 12 个 notebook |
| `customer-service/app/kb.py` | PDF → 向量库 → `search_kb` 工具 |
| `customer-service/app/db.py` | SQLite 订单工具（含退款校验） |
| `customer-service/app/agent.py` | Agent + HITL 中间件 |
| `customer-service/app/main.py` | FastAPI 三个接口 |
| `customer-service/app/static/index.html` | 前端聊天 + 审批卡片 |
| `customer-service/data/orders.db` | 订单库（5 单） |
| `customer-service/data/售后服务手册.pdf` | 知识库（6 章） |
| `customer-service/make_data.py` | 一键重建数据 |
| `customer-service/test_client.py` | 端到端测试 |
| `scripts/check_env.py` | 环境自检 |
| `scripts/setup.ps1` | 一键部署 |
| `docs/` | 5 份交付文档 + Word 合集 |

---

## 附录 C　报错对照（速查版）

| 报错关键词 | 原因 | 一行解决 |
|---|---|---|
| `Invalid API-key` | Key 错/带空格 | 重新复制，等号后不留空格 |
| `#overdue` | 欠费 | 控制台充值 |
| `Access to model denied` | 没开通模型 | 控制台开通或换模型 |
| `429` | 限流/额度 | 等几秒、降频、充值 |
| `Model not exist` | 模型名错 | 用控制台准确名称 |
| `batch size ... 10` | embedding 批量超限 | `chunk_size=10` |
| `APIConnectionError` | 网络/代理 | 关代理、设 `NO_PROXY`、换热点 |
| `No module named` | 内核/解释器错 | 用 `.venv\Scripts\python.exe` |
| `10048 bind` | 端口占用 | 换端口 `--port 8124` |
| `asyncio.run ... running event loop` | Jupyter 里调 `asyncio.run` | 改 `await` |
| `InvalidUpdateError` | 并行写无 reducer 字段 | 加 `Annotated[..., operator.add]` |
| 中文乱码 `åå` | 控制台编码 | `$env:PYTHONIOENCODING='utf-8'` |
| `Failed to reach mermaid.ink` | 图渲染需联网 | 改用 `print(nodes)` |
| `chromium ... profile` | 重复启动浏览器 | 用新 `--user-data-dir` |

---

## 附录 D　术语中英对照（看英文文档用）

| 中文 | 英文 | 一句话 |
|---|---|---|
| 智能体 | Agent | 模型 + 工具 + 循环 |
| 工具调用 | Tool Calling / Function Calling | 模型输出「调用哪个函数、参数是什么」 |
| 检索增强生成 | RAG（Retrieval-Augmented Generation） | 先查资料再回答 |
| 向量化 | Embedding | 把文本变成一串数字 |
| 向量库 | Vector Store | 存向量、按相似度检索 |
| 切分 | Chunking / Splitting | 长文档切成小块 |
| 父子块 | Parent-Child Chunking | 小块检索、大块给模型 |
| 混合检索 | Hybrid Retrieval | 关键词 + 语义 |
| 重排 | Rerank | 对候选再排一次序 |
| 召回率 | Recall@k | 前 k 条里有没有正确答案 |
| 检查点 | Checkpoint | 保存图的状态快照 |
| 线程 | Thread | 一个会话 ID |
| 人工介入 | Human-in-the-loop（HITL） | 关键操作等人点头 |
| 中断 | Interrupt | 流程暂停，等待输入 |
| 中间件 | Middleware | 插在循环固定时点的钩子 |
| 结构化输出 | Structured Output | 让模型按 schema 返回 JSON |
| 流式输出 | Streaming | 边生成边返回 |
| 状态图 | StateGraph | 用状态+节点+边描述流程 |
| 条件边 | Conditional Edge | 按条件决定走哪条路 |
| 子图 | Subgraph | 图里的图（可复用模块） |
| 长期记忆 | Long-term Memory / Store | 跨会话保存的用户信息 |
| 深度智能体 | Deep Agent | 自带文件系统/子 Agent 的 Agent |

---

## 附录 E　本项目「踩坑记录」精选（面试可讲）

| # | 坑 | 现象 | 解决 |
|---|---|---|---|
| 1 | 百炼欠费 | `400 ... #overdue` | 充值后恢复 |
| 2 | embedding 批量上限 | `batch size ... larger than 10` | `chunk_size=10` |
| 3 | 端口占用 | `Errno 10048` | 换 8123 |
| 4 | Jupyter 里 asyncio | `asyncio.run() cannot be called from a running event loop` | 改 `await` |
| 5 | PowerShell 调 API 乱码 | `åå` | 用 Python 测试 / 设 UTF-8 |
| 6 | `.ps1` 中文乱码 | 脚本解析报错 | 存 UTF-8 **with BOM** |
| 7 | 改 PATH 不生效 | `uv 不是命令` | 重开终端 |
| 8 | `uv.toml` 键报错 | 配置解析失败 | `python-install-dir` 只能走环境变量 |
| 9 | 图渲染失败 | `Failed to reach mermaid.ink` | 打印节点列表代替 |
| 10 | 审批后无法恢复 | 换了 `thread_id` | `/resume` 必须同 ID |
| 11 | 中文 BM25 失效 | 检索不到 | 自定义 `preprocess_func`（二元组） |
| 12 | `ParentDocumentRetriever` 无 `from_documents` | 方法不存在 | 用 `add_documents` |
| 13 | store 值类型是 dict | `'dict' has no attribute 'content'` | 取 `text` 字段 |
| 14 | `SummarizationMiddleware` 缺 backend | `TypeError: missing 'backend'` | `backend=StateBackend()` |
| 15 | 浏览器缓存旧页面 | 截图/界面不更新 | 关旧窗口 + 时间戳参数 |

---

**—— 手册完 ——**

> 遇到本手册没覆盖的问题，优先看：`docs/02-部署运维手册.md` 的「七、常见故障排查」。
