# 02 · messages 多轮对话

`messages` 是一个列表，角色有三种：

- `system`：设定身份与规则（放最前）
- `user`：用户说的话
- `assistant`：模型之前的回复（多轮时手动塞回去）

```python
messages = [
    {"role": "system", "content": "你是简洁的中文助手。"},
    {"role": "user", "content": "我叫小明"},
    {"role": "assistant", "content": "你好小明！"},
    {"role": "user", "content": "我叫什么？"},
]
```

注意：模型**本身没有记忆**，每轮都要把完整历史重新发过去（第 7 章会用 checkpointer 自动化）。
