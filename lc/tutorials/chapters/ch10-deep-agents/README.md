# Chapter 10 · Deep Agents

`deepagents` 提供「更重的 Agent」：内置规划（todo）、子代理、文件系统、上下文压缩。

```python
from deepagents import create_deep_agent

agent = create_deep_agent(model=llm, tools=[search])
result = agent.invoke({"messages": [{"role": "user", "content": "调研 XX 并写报告"}]})
```

适用：长任务、需要多步规划、需要落盘产物的场景。本项目依赖里已有 `deepagents`。

## 讲义索引

- [01 · 什么是 Deep Agents](01-what-is.md)
- [02 · create_deep_agent](02-create-deep-agent.md)
- [03 · 上下文管理](03-context.md)
