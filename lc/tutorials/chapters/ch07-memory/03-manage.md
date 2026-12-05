# 03 · 长对话管理

## 1. 四种策略

| 方案 | API | 介绍 |
| --- | --- | --- |
| Trim | `@before_model` | 手动裁剪头尾 |
| Delete | `RemoveMessage` | 按 id 物理删除 |
| Summarize | `SummarizationMiddleware` | 自动摘要 + 保留最近消息 |
| ContextEdit | `ContextEditingMiddleware` | 清空旧工具输出 |

## 2. Trim（裁剪）

```python
@before_model
def trim_messages(state, runtime):
    messages = state["messages"]
    if len(messages) <= 3:
        return None                      # 不改动
    return {"messages": [messages[0], *messages[-3:]]}   # 保留第 1 条 + 最近 3 条
```

## 3. Delete（删除）

```python
from langchain.messages import RemoveMessage
from langgraph.graph.message import REMOVE_ALL_MESSAGES

def delete_messages(state):
    messages = state["messages"]
    if len(messages) > 2:
        return {"messages": [RemoveMessage(id=m.id) for m in messages[:-2]]}

def delete_all_messages(state):
    return {"messages": [RemoveMessage(id=REMOVE_ALL_MESSAGES)]}
```

## 4. Summarize（摘要）

```python
from langchain.agents.middleware import SummarizationMiddleware

agent = create_agent(
    model=llm,
    tools=[],
    middleware=[
        SummarizationMiddleware(
            model=llm,
            trigger=("tokens", 4000),     # 达到 4000 token 触发
            keep=("messages", 20),        # 保留最近 20 条
            summarizer=Summary_llm,       # 用另一个模型写摘要
        ),
    ],
    checkpointer=InMemorySaver(),
)
```

### trigger 写法

| 写法 | 含义 |
| --- | --- |
| `("messages", 50)` | 消息数达到 50 |
| `("fraction", 0.8)` | 达到模型最大输入的 80% |
| `[("fraction", 0.8), ("messages", 100)]` | 列表 = 或（任一满足即触发） |

## 5. ContextEditing（清旧工具输出）

不摘要、不删消息，把较早的工具结果替换成 `[cleared]` 占位符：

```python
from langchain.agents.middleware import ContextEditingMiddleware, ClearToolUsesEdit

agent2 = create_agent(
    model=llm,
    tools=[],
    middleware=[
        ContextEditingMiddleware(edits=[ClearToolUsesEdit(trigger=1000, keep=3)]),
    ],
)
```

- `trigger=1000`：上下文到 1000 token 时触发
- `keep=3`：保留最近 3 条工具结果

## 6. 选择建议

- 想**省 token**：先 Trim（便宜），再 ContextEdit（保留对话结构）
- 想**保留信息**：Summarize（压缩而非丢弃）
- 想**彻底重来**：Delete

## 7. 踩坑记录

老师在第 3 节遇到 `ModuleNotFoundError`，原因是 `ClearToolUsesEdit` 的导入路径写错。正确写法：

```python
from langchain.agents.middleware import (
    before_model,
    SummarizationMiddleware,
    ContextEditingMiddleware,
    ClearToolUsesEdit,
)
from langchain.messages import RemoveMessage
from langgraph.graph.message import REMOVE_ALL_MESSAGES
```

`RemoveMessage` 在 `langchain.messages`（也可从 `langchain_core.messages` 导入），
`REMOVE_ALL_MESSAGES` 在 `langgraph.graph.message`，`ClearToolUsesEdit` 在 `langchain.agents.middleware`。
