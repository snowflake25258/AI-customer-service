# 04 · 官方 SDK vs LangChain

| | OpenAI 官方 SDK | LangChain |
| --- | --- | --- |
| 包名 | `openai` | `langchain-openai` |
| 定位 | 官方客户端，只管「发请求/收响应」 | 上层框架，管「编排/工具/记忆/Agent」 |
| 核心对象 | `client.chat.completions.create(...)` | `ChatOpenAI(...).invoke(...)` |
| 底层协议 | 同一套 Chat Completions API | 同一套（就是上一节的兼容协议） |
| 返回对象 | `ChatCompletion` | `AIMessage`（多了 `type`、`usage_metadata`） |

判断标准：

- 只调一次模型、简单脚本 → 官方 SDK 足够
- 要串联提示词、工具、检索、多轮 → 用 LangChain
