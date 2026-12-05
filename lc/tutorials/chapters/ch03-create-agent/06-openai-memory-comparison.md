# 06 · 与 OpenAI 手写记忆对比

```python
messages = []                              # 这就是你的「记忆」

messages.append({"role": "user", "content": "我叫小明"})
resp = client.chat.completions.create(model=MODEL, messages=messages)
messages.append({"role": "assistant", "content": resp.choices[0].message.content})

messages.append({"role": "user", "content": "我叫什么？"})   # 第 2 轮
resp2 = client.chat.completions.create(model=MODEL, messages=messages)
print(resp2.choices[0].message.content)    # 小明
```

| | 手写 | LangChain |
| --- | --- | --- |
| 存历史 | 自己在列表里 `append` | checkpointer 自动存 |
| 每轮发送 | 整个列表 | 只发新消息，框架补历史 |
| 多会话隔离 | 自己建多个列表 | 不同 `thread_id` |
| 落盘 | 要自己写文件/库 | 换持久化 checkpointer |
