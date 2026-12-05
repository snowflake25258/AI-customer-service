# 交付文档索引

> 项目：LangChain / LangGraph 智能客服 Agent 全栈工程
> 整理：2025-12　适用：课程结课交付 / 简历项目 / 面试准备

| 文档 | 内容 | 适合谁看 |
|---|---|---|
| [01-项目介绍.md](01-项目介绍.md) | 项目是什么、技术栈版本、架构图、能力清单、量化指标、目录树、扩展方向 | 老师验收、面试官、协作同事 |
| [02-部署运维手册.md](02-部署运维手册.md) | 环境要求、uv 安装与 9 个变量、三个子项目部署、数据库运维、20+ 故障排查、巡检清单、安全与成本、验收 checklist | 运维、接手的人、自己重装环境 |
| [03-知识点总览.md](03-知识点总览.md) | 按 13 个模块梳理概念/API/坑/一句话记忆，末尾 12 条速记卡 | 复习、面试前 5 分钟 |
| [04-面试简历.md](04-面试简历.md) | 3 版简历条目（STAR）、技能分层、10 个项目亮点、60 秒/3 分钟自我介绍、避坑 | 求职 |
| [05-面试问题与答案.md](05-面试问题与答案.md) | 75 题（RAG/Agent/记忆/中间件/LangGraph/工程/场景）+ 4 道手写题 + 反问 | 求职 |

## 项目位置

```
D:\uv-homework\
├─ lc\                LangChain 课程复刻（50 篇讲义 / 47 notebook）
├─ lg\                LangGraph 教程（10 notebook）
├─ customer-service\  客服 Agent（PDF + SQLite + HITL + FastAPI + 前端）
├─ screenshots\       过程与成果截图
└─ 交付文档\          本目录
```

## 一句话版本

用 uv 管环境，用 LangChain 造 Agent，用 LangGraph 管状态与中断，用 FastAPI 把它变成能给人用的产品；
知识来自 PDF，数据来自真实数据库，退款必须人工审批。

## 快速开始

```powershell
# 1) 客服系统
cd D:\uv-homework\customer-service
D:\uv-homework\lc\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8123
# 打开 http://127.0.0.1:8123

# 2) 课程 notebook
cd D:\uv-homework\lc
.\.venv\Scripts\python.exe -m jupyter lab
```

## 文档清单（含 Word 合集）

| 文件 | 说明 |
|---|---|
| `01-项目介绍.md` … `05-面试问题与答案.md` | 五份正文 |
| `交付文档合集.docx` | 上述五份合并成 Word（可直接打印/发送） |
