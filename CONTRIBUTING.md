# 贡献指南

> 这是个教学与个人项目，欢迎提 Issue / PR。下面几条是为了让改动好验收。

---

## 一、环境准备

```powershell
git clone https://github.com/<你的用户名>/AI-customer-service.git
cd AI-customer-service/lc
uv sync
```

首次还需要：

```powershell
uv pip install nbclient nbformat reportlab pypdf fastapi "uvicorn[standard]" `
                langgraph-checkpoint-sqlite langgraph-checkpoint-postgres psycopg[binary]
```

密钥：复制 `lc/.env.example` 为 `lc/.env`，填入自己的百炼 Key。
**不要把 `.env` 提交上来。**

---

## 二、提交前必须自检

```powershell
# 1) 三项结构检查（与 CI 完全一致）
python scripts/ci/check_notebooks.py
python scripts/ci/check_python.py
python scripts/ci/check_secrets.py

# 2) 本机跑过要改的 notebook（确保 0 error）
```

装了钩子的话，提交时会自动拦截 `.env` / 真实 Key / 超大文件。
钩子来自 [`tools/pre-commit`](tools/pre-commit)，安装：

```powershell
Copy-Item tools/pre-commit .git/hooks/pre-commit -Force
```

---

## 三、Commit 规范

用 Conventional Commits 前缀，一句话说清「做了什么」：

| 前缀 | 用途 | 示例 |
|---|---|---|
| `feat:` | 新功能 / 新章节 | `feat: 增加 ch09 混合检索 notebook` |
| `fix:` | 修 bug | `fix: 修复 HITL 恢复时 thread_id 不一致` |
| `docs:` | 只改文档 | `docs: 补充 API 报错对照表` |
| `chore:` | 构建 / 工具 / 依赖 | `chore: 升级 langchain 到 1.5.1` |
| `refactor:` | 不改行为的重构 | `refactor: 抽出 kb.py 的检索器构建` |
| `test:` | 测试 | `test: 增加驳回路径的断言` |

标题不超过 50 字；正文写「为什么」而不是「改了什么」。

---

## 四、Notebook 约定（重要）

1. **命名跟课程一致**：`02-split-embed.ipynb`、`07-rag-hybrid.ipynb`，不要自创编号。
2. **结构一致**：顶部用注释块写「本节内容」，每段代码前有 markdown 说明。
3. **执行后提交**：提交前 `Run All` 跑通，保留输出（便于对照）。
4. **不要提交报错输出**：如果必须记录报错，把 traceback 贴到 markdown 里说明，而不是留一个 error output。
5. **密钥只从环境变量读**：统一 `load_dotenv(...)` + `os.getenv`。

---

## 五、PR 流程

1. Fork → 从 `main` 拉分支：`git checkout -b feat/xxx`
2. 改完跑第二节的三条检查
3. 提交并推送到自己的 fork
4. 提 PR，描述里写清：
   - 改了什么
   - 为什么改（对应 Issue 编号）
   - 怎么验证（命令 / 截图 / notebook 输出）
5. CI 绿灯后合并

---

## 六、不要做的事

| ❌ 不要 | 原因 |
|---|---|
| 提交 `.env`、真实 Key、账号密码截图 | 泄露即被盗刷 |
| 提交 `.venv`、`*.sqlite`、`*.zip` | 体积大、可重建 |
| 修改 `lc/pyproject.toml` 加个人依赖 | 保持与课程一致；辅助依赖走 `uv pip` |
| 大改 notebook 编号或删除章节 | 破坏与讲义的对应关系 |
| 提交带 error 输出的 notebook | CI 之外的验收会被判为「没跑通」 |

---

## 七、目录职责

| 目录 | 放什么 |
|---|---|
| `lc/chapters` | 讲义 markdown（按章分目录） |
| `lc/scripts` | 可执行 notebook / 脚本（按章分目录） |
| `lg/tutorial` | LangGraph 教程 notebook |
| `customer-service/app` | 服务端代码（一个模块一件事） |
| `docs` | 交付文档 |
| `scripts` | 一键脚本与 CI 检查 |
| `tools` | 开发辅助（pre-commit、清理脚本） |

---

有疑问先开 Issue，别直接大改。
