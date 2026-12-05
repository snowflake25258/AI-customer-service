# 05 · AgentState 与 thread_id

```python
from langgraph.checkpoint.memory import InMemorySaver
from langchain_core.utils.uuid import uuid7

agent = create_agent(model=llm, tools=[], checkpointer=InMemorySaver())
config = {"configurable": {"thread_id": str(uuid7())}}

agent.invoke({"messages": [{"role": "user", "content": "北京天气怎么样？"}]}, config=config)
# 复用同一个 thread_id → 自动带上历史
agent.invoke({"messages": [{"role": "user", "content": "明天呢？"}]}, config=config)
```

- `thread_id` 相同 = 同一段会话
- `InMemorySaver` 只存在内存，进程结束就没了（生产换 SqliteSaver / PostgresSaver）
- 记忆详解见 Chapter 7
