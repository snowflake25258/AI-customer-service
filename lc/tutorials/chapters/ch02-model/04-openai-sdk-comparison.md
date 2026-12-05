# 04 · 与官方 SDK 对照

| 场景 | 官方 SDK | LangChain |
| --- | --- | --- |
| 发起对话 | `client.chat.completions.create(model=..., messages=[...])` | `llm.invoke("...")` 或 `llm.invoke([HumanMessage(...)])` |
| 多轮 | 自己维护 `messages` 列表 | 同上，或交给 checkpointer |
| 绑定工具 | `tools=[{"type": "function", ...}]` | `llm.bind_tools([...])` |
| 取内容 | `resp.choices[0].message.content` | `resp.content` |
| 取工具调用 | `resp.choices[0].message.tool_calls` | `resp.tool_calls` |
