# 第二部分　部署与运行（一步一步照做）

> 面向：从没装过 Python 环境的人。
> 目标：30 分钟内让三套东西跑起来——课程 notebook、LangGraph 教程、客服 Agent 网站。

---

## 0. 先确认三件事

| 检查项 | 怎么查 | 要求 |
|---|---|---|
| 系统 | `winver` | Windows 10 1809 以上 / Windows 11 |
| 磁盘 | 打开「此电脑」 | D 盘至少 **3 GB** 空闲 |
| 网络 | 浏览器打开 baidu.com | 能上网；能访问阿里云 |

本项目全部装在 **D 盘**，不碰 C 盘、不污染系统 Python。

---

## 1. 安装 uv（Python 环境管理器）

### 1.1 一条命令安装

打开 **PowerShell**（开始菜单搜 "PowerShell" → 右键「以管理员身份运行」**不需要**，普通权限即可）：

```powershell
irm https://astral.sh/uv/install.ps1 | iex
```

装完默认在 `C:\Users\你的用户名\.local\bin\uv.exe`。

### 1.2 移到 D 盘（推荐）

```powershell
# 建目录
New-Item -ItemType Directory -Force -Path "D:\UVProgram\uv" | Out-Null

# 复制过去
Copy-Item "$env:USERPROFILE\.local\bin\uv.exe" "D:\UVProgram\uv\uv.exe" -Force

# 加进 PATH（用户级，永久）
$p = [Environment]::GetEnvironmentVariable("Path","User")
if ($p -notlike "*D:\UVProgram\uv*") {
    [Environment]::SetEnvironmentVariable("Path", "$p;D:\UVProgram\uv", "User")
}
```

### 1.3 验证

**关掉 PowerShell 再重新打开**（PATH 才会生效），然后：

```powershell
uv --version
```

看到类似 `uv 0.13.8 (...)` 就成功。

> 如果提示「无法将 uv 项识别为 cmdlet」：
> ① 没重开终端　② PATH 没加对　③ 直接用绝对路径 `D:\UVProgram\uv\uv.exe --version`

---

## 2. 准备 Python 3.13

```powershell
uv python install 3.13
uv python list
```

第二条命令能看到 `cpython-3.13.x-windows-x86_64-none` 即可。

> uv 会自己下载并管理 Python，**不需要**去 python.org 手动装。

---

## 3. 拉取项目依赖

```powershell
cd D:\uv-homework\lc
uv sync
```

第一次会下载约 300 MB，等 1–3 分钟。成功标志：

```
Resolved 120 packages in 3.2s
Installed 120 packages in 12.4s
```

此时 `D:\uv-homework\lc\.venv\` 已生成，里面是独立的 Python 环境。

### 3.1 装辅助依赖（一次就行）

```powershell
$env:Path = "D:\UVProgram\uv;" + $env:Path
uv pip install nbclient nbformat psycopg[binary] langgraph-checkpoint-sqlite `
                langgraph-checkpoint-postgres reportlab pypdf fastapi "uvicorn[standard]"
```

> 为什么分两步：`pyproject.toml` 是老师给的原始文件，不随便改；
> 辅助依赖用 `uv pip install` 装进环境，不影响项目声明。

---

## 4. 配置 API Key

照 **第一部分《API 连接指南》** 做完，确保：

```
D:\uv-homework\lc\.env   存在，且有 3 个值
```

然后验证：

```powershell
cd D:\uv-homework\lc
.\.venv\Scripts\python.exe D:\uv-homework\scripts\check_env.py
```

**全部 ✅ 才能继续**。如果密钥那几行是 ❌，回到第一部分第 4 节。

---

## 5. 运行方式 A：Jupyter Notebook（看课程）

### 5.1 启动

```powershell
cd D:\uv-homework\lc
.\.venv\Scripts\python.exe -m jupyter lab
```

浏览器自动打开 `http://localhost:8888`，左侧就是文件树。

### 5.2 打开一个 notebook

依次点开：`tutorials` → `scripts` → `ch03` → `minimal.ipynb`

### 5.3 选对内核（关键）

右上角会显示内核名，必须是 **`Python 3.13.18 (lc)`**。
如果不是，点它 → 选择 `Python 3.13.18 (lc)`（或 `lc`）。

> 选错内核的典型表现：`ModuleNotFoundError: No module named 'langchain'`。

### 5.4 运行

- 单个 cell：`Shift + Enter`
- 全部运行：菜单 `Run` → `Run All Cells`

### 5.5 关闭

浏览器标签关掉，回到 PowerShell 按 `Ctrl + C` 两次。

---

## 6. 运行方式 B：命令行脚本

想看纯 `.py` 脚本怎么跑：

```powershell
cd D:\uv-homework\lc\tutorials\scripts\ch3.5-functioncall
D:\uv-homework\lc\.venv\Scripts\python.exe 06_calculator.py
```

预期输出（多工具 Function Calling 演示）：

```
用户: 帮我算一下 (12 + 8) * 3 等于多少
[工具调用] add({'a': 12, 'b': 8})
[工具结果] 20
[工具调用] multiply({'a': 20, 'b': 3})
[工具结果] 60
AI: (12 + 8) * 3 = 60
```

---

## 7. 运行客服 Agent 网站（重点）

### 7.1 第一步：生成数据（只需一次）

```powershell
cd D:\uv-homework\customer-service
D:\uv-homework\lc\.venv\Scripts\python.exe make_data.py
```

预期输出：

```
已生成 PDF: D:\uv-homework\customer-service\data\售后服务手册.pdf (4136 字节)
已生成数据库: D:\uv-homework\customer-service\data\orders.db (20480 字节)
订单数: 5 客户数: 3
```

### 7.2 第二步：启动服务

```powershell
cd D:\uv-homework\customer-service
D:\uv-homework\lc\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8123
```

看到 `Application startup complete.` 就是起来了。

> **端口说明**：用 8123，不用默认 8000。
> 因为 8000 经常被别的程序占用，会报
> `[Errno 10048] error while attempting to bind on address`。

### 7.3 第三步：浏览器打开

```
http://127.0.0.1:8123
```

会看到聊天界面，标题「智能客服 · HITL 演示」。

### 7.4 第四步：演示 HITL（人工审批）

在输入框依次输入：

**① 先问政策（走知识库）**

```
七天无理由退货有什么条件？
```

预期：AI 引用 PDF 手册回答「签收后 7 天内、未拆封、运费买家承担…」。

**② 再查订单（走数据库）**

```
帮我查一下订单 ORD2024001
```

预期：AI 返回商品、金额、状态（已签收）、物流单号。

**③ 最后申请退款（触发审批）**

```
订单 ORD2024001 有质量问题，帮我退款 899 元
```

预期：页面弹出**黄色审批卡片** 👇

```
⚠️ 需要人工审批：退款操作
工具：process_refund    说明：退款属于高风险操作，需人工核对订单与金额后执行
参数：{"order_id":"ORD2024001","amount":899,"reason":"商品质量问题..."}
┌────────────────────────────────────────────┐
│ 请输入审批意见（例如：核实订单无误，同意退款…）│
└────────────────────────────────────────────┘
[✅ 通过并执行]  [❌ 驳回]
```

**④ 填写意见并点「通过」**

```
核实订单 ORD2024001 确有质量问题，同意全额退款 899 元
```

预期：出现 `人工审批：通过 ｜ 意见：…` 的系统提示，然后 AI 回复退款结果。

**⑤ 验证数据库真的变了**

新开一个 PowerShell：

```powershell
D:\uv-homework\lc\.venv\Scripts\python.exe -c "import sqlite3; print(list(sqlite3.connect(r'D:\uv-homework\customer-service\data\orders.db').execute('select order_id,status from orders')))"
```

预期：`ORD2024001` 的状态从 `已签收` 变成 **`已退款`**。

> 想再演示一遍「驳回」？用 `ORD2024003`（机械键盘），审批时点「驳回」，
> 状态会保持 `已签收`，AI 会引用手册解释「超过 7 天且非质量问题」。

### 7.5 停止服务

在运行服务的窗口按 `Ctrl + C`。

---

## 8. 运行测试脚本（验证全链路）

```powershell
# 先确保服务还在运行（7.2 的窗口别关）
cd D:\uv-homework\customer-service
D:\uv-homework\lc\.venv\Scripts\python.exe test_client.py
```

预期输出片段：

```
审批前 ORD2024001 状态: 已签收

=== 1. /chat 返回 ===
{
  "type": "interrupt",
  "interrupt": { "actions": [ { "tool": "process_refund", "args": {...} } ] }
}

=== 2. /resume（approve）返回 ===
{ "type": "message", "content": "已经帮您提交啦～…" }

审批后 ORD2024001 状态: 已退款
```

---

## 9. 可选：PostgreSQL（检查点落盘）

> 不装也不影响前面所有功能，只有 `ch07/5.postgres_memory.ipynb` 需要。

### 9.1 准备便携版

把 `pgsql-17.2.zip` 解压到 `D:\pg\`，得到 `D:\pg\pgsql\bin\`。

### 9.2 初始化（只一次）

```powershell
D:\pg\pgsql\bin\initdb.exe -D D:\pg\data -U postgres -A trust -E UTF8 --locale=C
```

### 9.3 启动（端口 5433，避开系统默认）

```powershell
D:\pg\pgsql\bin\pg_ctl.exe -D D:\pg\data -o "-p 5433" -l D:\pg\postgres.log start
```

### 9.4 验证

```powershell
D:\pg\pgsql\bin\psql.exe -p 5433 -U postgres -h 127.0.0.1 -c "select version();"
```

### 9.5 停止

```powershell
D:\pg\pgsql\bin\pg_ctl.exe -D D:\pg\data stop
```

> **每次重启电脑后都要手动启动一次**（便携版不注册服务）。

---

## 10. 启动常见问题

| 现象 | 原因 | 解决 |
|---|---|---|
| `uv : 无法将"uv"识别为 cmdlet` | PATH 没生效 | 重开终端；或用绝对路径 |
| `uv sync` 卡住 | 网络慢 | 换镜像（见运维手册第 2.3 节） |
| notebook 报 `No module named langchain` | 内核选错 | 右上角切到 `Python 3.13.18 (lc)` |
| `8123 被占用` | 上次没关干净 | 换端口 `--port 8124`；或结束进程 |
| `Application startup failed` + 端口占用 | 同端口有旧进程 | `Get-NetTCPConnection -LocalPort 8123` 查 PID 后 `Stop-Process` |
| 页面打开空白 | 前端没加载 | `Ctrl + F5` 强刷；确认 URL 是 `127.0.0.1:8123` |
| 申请退款不弹审批卡 | 模型没调 `process_refund` | 明确说「申请退款」；或重开新会话 |
| 审批后没反应 | `thread_id` 不一致 | 刷新页面会换会话，审批要在同一页面完成 |
| `APIConnectionError` | 网络/代理 | 见第一部分第 6 节网络排查 |
| PowerShell 报「禁止运行脚本」 | 执行策略 | `Set-ExecutionPolicy -Scope Process Bypass` |

---

## 11. 日常运维（记住这 5 条）

```powershell
# 1. 启动服务
cd D:\uv-homework\customer-service
D:\uv-homework\lc\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8123

# 2. 健康检查
Invoke-RestMethod http://127.0.0.1:8123/health     # {"ok":true}

# 3. 备份数据库
Copy-Item data\orders.db "data\orders_$(Get-Date -Format yyyyMMdd).db"

# 4. 重置演示数据（退款记录清空）
D:\uv-homework\lc\.venv\Scripts\python.exe make_data.py

# 5. 环境自检
D:\uv-homework\lc\.venv\Scripts\python.exe D:\uv-homework\scripts\check_env.py
```

---

## 12. 答辩 / 演示顺序（建议）

1. **30 秒**：打开 README，讲项目结构（课程 + 客服系统）
2. **1 分钟**：打开 `lg/tutorial/03_react_agent.ipynb`，展示 ReAct 图与运行日志
3. **2 分钟**：打开客服网站，问政策（RAG）→ 查订单（数据库）
4. **2 分钟**：申请退款 → 展示审批卡片 → 填意见 → 通过 → 查数据库已变
5. **1 分钟**：驳回一单，展示「状态不变 + 模型引用手册解释」
6. **1 分钟**：展示 `docs/` 里的 5 份交付文档
7. **收尾**：讲踩过的坑（欠费、批量上限、端口、编码），证明真跑过

> 提前把服务启动好、订单状态重置好，避免现场等模型。
