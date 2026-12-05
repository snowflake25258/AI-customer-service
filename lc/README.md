# LangChain 学习项目（uv 管理）

基于老师给的 `pyproject.toml`（`lc` v0.2.0）搭建，依赖用 **uv** 同步，
Python 解释器来自 `.venv`（uv 创建，Python 3.13.18）。

## 快速开始

```powershell
cd D:\uv-homework\lc

uv sync                 # 按 uv.lock 还原环境（首次会建 .venv）
uv tree                 # 看依赖树（109 个包）

uv run tutorials/01_hello.py        # 环境自检
uv run tutorials/02_prompt_chain.py # 提示词 + 链（离线，用假模型）
uv run tutorials/03_splitter_bm25.py# 文本切分 + BM25 检索
uv run tutorials/04_faiss_rag.py    # FAISS 向量检索（本地假向量，可离线跑）
```

## 目录结构

```
lc\
├── .venv\                    # uv 创建的虚拟环境（不要提交）
├── .vscode\settings.json     # VS Code：解释器指向 .venv
├── .env                      # 本地密钥（不要提交）
├── .env.example              # 密钥模板（可提交）
├── .gitignore
├── pyproject.toml            # 依赖声明（老师给的）
├── uv.lock                   # 锁定版本
├── README.md
├── check_env.py              # 依赖自检
├── test_环境验证.ipynb        # 验证用 Notebook
└── tutorials\                # 分步示例
    ├── 01_hello.py
    ├── 02_prompt_chain.py
    ├── 03_splitter_bm25.py
    └── 04_faiss_rag.py
```

## 关于 API Key

`tutorials\` 里的示例默认**不需要联网也不需要 Key**（用 `FakeListChatModel` 和
本地哈希向量演示链路）。要接真模型时：

1. 把 Key 填进 `.env`（参考 `.env.example`）
2. 用 `python-dotenv` 读取：

```python
from dotenv import load_dotenv
load_dotenv()

from langchain_openai import ChatOpenAI
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
```

## 在 VS Code 里

1. 打开文件夹 `D:\uv-homework\lc`
2. 首次会问「是否信任此文件夹」，选信任
3. 状态栏应显示 `Python 3.13.18 ('lc')`（`.venv`）
4. `test_环境验证.ipynb` 右上角选择内核 → `.venv` 那个 Python 即可运行

## 常用命令

| 目的 | 命令 |
| --- | --- |
| 加依赖 | `uv add 包名` |
| 加开发依赖 | `uv add --dev pytest` |
| 删依赖 | `uv remove 包名` |
| 同步环境 | `uv sync` |
| 看依赖树 | `uv tree` |
| 在环境里跑 | `uv run 脚本.py` |
| 换 Python 版本 | `uv python pin 3.12` 然后 `uv sync --reinstall` |

---

## 百炼（DashScope）Qwen 调用

老师要求的「注册 API_KEY → 首次对话 → 字段打印 → token 计费」已经做成两个等价入口：

| 文件 | 用途 |
| --- | --- |
| `set_dashscope_key.ps1` | **先把 Key 永久写进用户环境变量**（输入不回显） |
| `first_chat.py` | 命令行版：四步全打印 |
| `dashscope_demo_百炼首次对话.ipynb` | Notebook 版：四步全打印（VS Code 里点▶） |
| `verify_key.cmd` | 老师要的那句 `echo 百炼 API Key 永久配置为：%DASHSCOPE_API_KEY:~0,10%*********` |

### 拿免费 Key

1. 打开 <https://bailian.console.aliyun.com/>，登录（需实名认证）并开通「百炼大模型服务」
2. 右上角 **API-KEY** → **创建我的 API-KEY** → 复制 `sk-...`
3. 新用户各模型有**免费额度**，`qwen-turbo` 最省；额度以控制台「费用与成本」为准

### 三步跑起来

```powershell
# ① 配置 Key（粘贴后回车，输入不回显）
powershell -ExecutionPolicy Bypass -File .\set_dashscope_key.ps1

# ② 重开一个终端（或重开 VS Code），确认变量生效
.\verify_key.cmd

# ③ 第一次对话 + 字段 + 计费
uv run first_chat.py
```

计费单价按老师给的：**输入 0.8 元 / 百万 tokens，输出 2.7 元 / 百万 tokens**。

