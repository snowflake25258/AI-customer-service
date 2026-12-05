# 第一部分　API 连接指南（从零到跑通）

> 这一部分解决一个问题：**怎样让代码连上大模型**。
> 全程约 15 分钟，跟着做即可，每一步都有「做什么 / 在哪做 / 怎么验证」。

---

## 1. 先搞懂三个值

连大模型只需要三个东西，缺一不可：

| 名称 | 长什么样 | 作用 | 本项目变量名 |
|---|---|---|---|
| **API Key** | `sk-` 开头的一长串 | 身份凭证，等于密码 | `DASHSCOPE_API_KEY` |
| **Base URL** | `https://dashscope.aliyuncs.com/compatible-mode/v1` | 服务地址（接口入口） | `DASHSCOPE_BASE_URL` |
| **模型名** | `qwen3.8-flash` | 用哪个模型 | `DASHSCOPE_MODEL` |

> 类比：API Key 是门禁卡，Base URL 是大楼地址，模型名是你要找的房间号。

本项目用的是**阿里云百炼（DashScope）**，它提供「OpenAI 兼容模式」——
意思是：代码里用 `langchain_openai.ChatOpenAI`，只要把 `base_url` 换成百炼的地址，
其余写法与调 OpenAI 完全一样。**换模型不用改代码，只改 `.env` 三个值。**

---

## 2. 注册与开通（在浏览器里做）

### 2.1 注册阿里云账号

1. 打开 <https://www.aliyun.com> → 右上角「注册」。
2. 用手机号注册，完成**实名认证**（个人认证即可，需身份证 + 人脸）。
   - 不实名 = 无法开通百炼，会提示「未实名」。

### 2.2 开通百炼服务

1. 打开 <https://bailian.console.aliyun.com>（百炼控制台）。
2. 首次进入会提示「开通服务」→ 点**开通**（免费开通，按量计费）。
3. 开通后进入控制台首页，左侧菜单能看到「模型服务」「API-KEY 管理」。

### 2.3 领免费额度 / 充值

- 新用户通常有**免费 token 额度**（以控制台「费用与成本」为准）。
- 额度用完或欠费时的典型报错：

```
400 Access denied, please make sure your account is in good standing.
... account is not in good standing ... #overdue
```

**看到 `#overdue` 就是欠费**，去「费用与成本 → 充值」充 10 元即可恢复。

---

## 3. 创建 API Key（最关键一步）

1. 百炼控制台 → 左侧「**API-KEY 管理**」（或右上角头像 → API-KEY）。
2. 点「**创建我的 API-KEY**」。
3. 起个名字（如 `lc-homework`），确定。
4. **立刻复制**弹出的 Key（`sk-` 开头），因为它**只完整显示一次**。
5. 粘贴到记事本暂存，下一步要写进 `.env`。

> ⚠️ 三个不要：
> - 不要发到微信群/QQ 群
> - 不要写进代码、不要截图（截图泄露也会被盗刷）
> - 不要提交到 GitHub

---

## 4. 写进 `.env` 文件

### 4.1 文件位置

```
D:\uv-homework\lc\.env
```

如果不存在，从模板复制：

```powershell
cd D:\uv-homework\lc
Copy-Item .env.example .env
notepad .env
```

### 4.2 内容（照抄，把 Key 换成你自己的）

```ini
DASHSCOPE_API_KEY=sk-你的真实key
DASHSCOPE_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
DASHSCOPE_MODEL=qwen3.8-flash
EMBED_MODEL=qwen3.7-text-embedding-flash
```

### 4.3 五个「必须遵守」的格式细节（90% 的失败都在这）

| 要求 | 错误示例 | 正确示例 |
|---|---|---|
| **不要加引号** | `DASHSCOPE_API_KEY="sk-xxx"` | `DASHSCOPE_API_KEY=sk-xxx` |
| **等号两边不要空格** | `DASHSCOPE_API_KEY = sk-xxx` | `DASHSCOPE_API_KEY=sk-xxx` |
| **一行一个，不要换行断开** | Key 太长手动回车 | 一行写完 |
| **不要中文标点** | `DASHSCOPE_API_KEY：sk-xxx` | 英文冒号/等号 |
| **保存为 UTF-8** | 记事本存成 ANSI/GBK | 记事本「另存为」→ 编码选 UTF-8 |

> 用记事本保存后，可用 PowerShell 检查有没有多余空格：
> `Get-Content D:\uv-homework\lc\.env | ForEach-Object { "[" + $_ + "]" }`
> 正常应该看到 `[DASHSCOPE_API_KEY=sk-xxx]`，方括号紧贴内容。

---

## 5. 验证连接（三种方法，任选其一）

### 方法 A：PowerShell 一行（最快）

```powershell
$key = (Get-Content D:\uv-homework\lc\.env | Select-String 'DASHSCOPE_API_KEY=').ToString().Split('=')[1]
$body = @{ model = "qwen3.8-flash"; messages = @(@{ role = "user"; content = "回复两个字：你好" }) } | ConvertTo-Json -Depth 5
Invoke-RestMethod -Uri "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions" `
  -Method Post -Headers @{ Authorization = "Bearer $key" } `
  -ContentType "application/json" -Body ([Text.Encoding]::UTF8.GetBytes($body))
```

成功会返回一个 JSON，里面有 `choices[0].message.content`。

### 方法 B：Python 脚本（推荐，和项目环境一致）

新建 `D:\uv-homework\lc\test_api.py`：

```python
from dotenv import load_dotenv
import os
from openai import OpenAI

load_dotenv(r"D:\uv-homework\lc\.env", override=True)

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url=os.getenv("DASHSCOPE_BASE_URL"),
)

print("Key 前缀:", os.getenv("DASHSCOPE_API_KEY")[:8] + "...")
print("Base URL:", os.getenv("DASHSCOPE_BASE_URL"))

# 1) 对话
r = client.chat.completions.create(
    model=os.getenv("DASHSCOPE_MODEL"),
    messages=[{"role": "user", "content": "回复两个字：你好"}],
    max_tokens=20,
)
print("✅ 对话成功:", r.choices[0].message.content)
print("   消耗 token:", r.usage.total_tokens)

# 2) 向量（RAG 要用）
e = client.embeddings.create(model="qwen3.7-text-embedding-flash", input=["测试文本"])
print("✅ 向量成功，维度:", len(e.data[0].embedding))
```

运行：

```powershell
cd D:\uv-homework\lc
.\.venv\Scripts\python.exe test_api.py
```

**预期输出**：

```
Key 前缀: sk-ws-xx...
Base URL: https://dashscope.aliyuncs.com/compatible-mode/v1
✅ 对话成功: 你好
   消耗 token: 18
✅ 向量成功，维度: 1024
```

### 方法 C：在 notebook 里验证

打开 `lc/tutorials/scripts/ch01/verify.ipynb` 或任意 notebook，运行第一个 cell。
如果能看到 AI 回复，说明环境 + Key 全通。

---

## 6. 报错对照表（照着查）

| 现象 / 报错 | 原因 | 解决办法 |
|---|---|---|
| `401 Invalid API-key provided` | Key 错、多空格、复制不全 | 重新复制 Key，检查等号后无空格 |
| `401 Unauthorized` + 你确认 Key 对 | `.env` 没被加载 | 确认 `load_dotenv(路径)` 指对了；加 `override=True` |
| `403 Access to model denied` | 没开通该模型 / 无权限 | 控制台「模型服务」里开通，或换模型 |
| `400 ... not in good standing ... #overdue` | **欠费** | 控制台充值 10 元，等 1–2 分钟 |
| `429 You exceeded your current request limit` | 免费额度/并发超限 | 等几秒重试；降频；充值 |
| `404 Model not exist` | 模型名拼错或已下线 | 用控制台「模型列表」里的准确名字 |
| `400 batch size ... larger than 10` | 百炼 embedding 单次最多 10 条 | `OpenAIEmbeddings(..., chunk_size=10)` |
| `APIConnectionError` / `Connection error` | **网络不通**（代理/VPN/DNS） | 见下一节「网络排查」 |
| `Timeout` / `ReadTimeout` | 网络慢或服务抖动 | 加大 `timeout=60`、重试 |
| `SSLError` | 代理证书问题 | 关代理或设置 `REQUESTS_CA_BUNDLE` |
| 中文输出乱码（`åå`） | 控制台编码问题，不是 API 问题 | 用 Python 运行，或设 `$env:PYTHONIOENCODING='utf-8'` |

### 网络排查（`APIConnectionError` 专用）

按顺序试：

1. **浏览器能否打开** <https://dashscope.aliyuncs.com>（能打开说明 DNS 正常）。
2. **是否开了代理/加速器**（Clash、V2Ray、公司 VPN）：
   - 先**关掉代理**再试（百炼是国内服务，走代理反而容易失败）。
   - 若必须开代理，给 Python 设例外：
     ```powershell
     $env:NO_PROXY = "dashscope.aliyuncs.com,aliyuncs.com,127.0.0.1,localhost"
     ```
3. **换网络**：手机热点试一次，能通说明是公司/校园网限制。
4. **看是否残留错误代理变量**：
   ```powershell
   Write-Output "HTTP_PROXY=$env:HTTP_PROXY"
   Write-Output "HTTPS_PROXY=$env:HTTPS_PROXY"
   ```
   有值但不是你设的 → 清空：`$env:HTTP_PROXY=""; $env:HTTPS_PROXY=""`
5. **curl 直连测试**：
   ```powershell
   curl.exe -I https://dashscope.aliyuncs.com/compatible-mode/v1/models
   ```
   返回 401 也算通（说明网络可达，只是没带 Key）。

---

## 7. 项目里哪里用到 Key

| 位置 | 怎么用 |
|---|---|
| `lc/.env` | 唯一存放处 |
| `lc/**/*.ipynb` | 每个 notebook 首格 `load_dotenv(...)` |
| `lc/tutorials/scripts/ch04/06_amap_toolruntime.py` | 额外读 `AMAP_API_KEY` |
| `customer-service/app/agent.py` | `load_dotenv(BASE_DIR.parent / "lc" / ".env")`，复用同一份 |
| `customer-service/app/kb.py` | embedding 用同一 Key |

**统一约定**：所有代码只读环境变量，**不硬编码**。
换 Key 只改 `.env` 一个文件，全部生效。

---

## 8. 安全与费用

### 8.1 三条铁律

1. `.env` 永远不进 Git（本项目 `.gitignore` 已排除）。
2. Key 泄露 → **立刻**去控制台「删除该 Key」并重建（旧 Key 立即失效）。
3. 不要在截图里露出 Key（打码或只露前 6 位）。

### 8.2 费用估算（按 2025 年价格量级）

| 操作 | 大约消耗 | 备注 |
|---|---|---|
| 一轮普通对话（500 字上下文） | 300–800 token | 几分钱 |
| 一次 RAG 问答（3 条检索结果） | 1000–2000 token | 含知识库文本 |
| 建一个 100 块的向量库 | 100 × 1024 维 | 一次性的 |
| 跑完 47 个 notebook | 约几十万 token | 约几元 |

省钱技巧：
- embedding 用 `qwen3.7-text-embedding-flash`（便宜）
- 检索 `top_k=3` 就够，别给 10 条
- 调试时 `max_tokens=100`
- 向量库跑一次就缓存，别反复建

---

## 9. 想换别家模型？只改三行

`.env` 里换掉三个值即可，代码一行不用动：

```ini
# 阿里云百炼（当前）
DASHSCOPE_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
DASHSCOPE_MODEL=qwen3.8-flash

# 换成 DeepSeek（示例）
# DASHSCOPE_BASE_URL=https://api.deepseek.com/v1
# DASHSCOPE_MODEL=deepseek-chat

# 换成 OpenAI 官方（示例）
# DASHSCOPE_BASE_URL=https://api.openai.com/v1
# DASHSCOPE_MODEL=gpt-4o-mini

# 换成 Ollama 本地（示例，需先 ollama pull qwen2.5）
# DASHSCOPE_BASE_URL=http://127.0.0.1:11434/v1
# DASHSCOPE_MODEL=qwen2.5
```

> 唯一例外：**embedding 模型必须支持**，换 embedding 后要**重建向量库**（维度可能不同）。

---

## 10. 一句话检查清单

- [ ] 阿里云已实名
- [ ] 百炼已开通
- [ ] 已创建 API Key 并保存
- [ ] `lc/.env` 已写好三个值，无引号无空格，UTF-8 编码
- [ ] 跑通 `test_api.py`，对话 + 向量都成功
- [ ] `.env` 确认不在 git 里（`git check-ignore -v lc/.env` 应输出匹配规则）
