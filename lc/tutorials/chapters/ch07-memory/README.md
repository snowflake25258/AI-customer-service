# Chapter 7 · 记忆

| 类型 | 说明 | 实现 |
| --- | --- | --- |
| 短期记忆 | 当前会话的历史 | checkpointer + `thread_id` |
| 长期记忆 | 跨会话的事实/偏好 | store（向量库/数据库） |

```python
from langgraph.checkpoint.memory import InMemorySaver
agent = create_agent(model=llm, tools=[], checkpointer=InMemorySaver())
```

持久化：把 `InMemorySaver` 换成 `SqliteSaver`（本地文件）或 `PostgresSaver`（生产）。
