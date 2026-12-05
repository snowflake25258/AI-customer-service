# Chapter 6 · 流式输出

```python
for chunk in llm.stream("写一段关于春天的散文"):
    print(chunk.content, end="", flush=True)
```

| 接口 | 用途 |
| --- | --- |
| `llm.stream(...)` | 逐 token 输出文本 |
| `llm.astream(...)` | 异步版 |
| `agent.stream(..., stream_mode="values")` | 按状态快照流式 |
| `agent.astream_events(...)` | 细粒度事件（工具调用、token） |
