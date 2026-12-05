# 02 · ToolRuntime 运行时上下文

本节讲新版的 `ToolRuntime` —— 工具访问运行时上下文的统一入口，**对模型隐藏**。

## 1. 什么是 ToolRuntime

工具需要访问运行时数据（对话历史、用户配置、长期记忆等）时，声明一个 `runtime: ToolRuntime` 参数。
这个参数对模型隐藏，模型看不到它。

```python
from langchain.tools import tool, ToolRuntime
from langchain.messages import HumanMessage

@tool
def get_last_user_message(runtime: ToolRuntime) -> str:
    """获取用户最近的一条消息。"""
    messages = runtime.state["messages"]
    for message in reversed(messages):
        if isinstance(message, HumanMessage):
            return message.content
    return "No user messages found"
```

`runtime` 上有三个东西：

| 属性 | 是什么 | 用途 |
| --- | --- | --- |
| `runtime.context` | 调用时传入的业务数据（`context=`） | 用户 ID、租户、权限 |
| `runtime.state` | 当前对话的状态（messages、自定义字段） | 短期记忆 |
| `runtime.store` | 跨会话的长期记忆（namespace + key） | 用户画像、偏好 |

## 2. 访问 context

```python
from dataclasses import dataclass

@dataclass
class UserContext:
    user_id: str

@tool
def get_account_info(runtime: ToolRuntime[UserContext]) -> str:
    """获取当前用户的账户信息。"""
    user_id = runtime.context.user_id
    return f"用户 {user_id} 的余额是 100 元"

agent = create_agent(model=llm, tools=[get_account_info],
                     context_schema=UserContext, checkpointer=InMemorySaver())

result = agent.invoke(
    {"messages": [HumanMessage("我的余额是多少？")]},
    config={"configurable": {"thread_id": "t1"}},
    context=UserContext(user_id="user123"),
)
```

## 3. 访问 State

```python
@tool
def get_user_id(runtime: ToolRuntime) -> str:
    """获取当前会话的用户 ID。"""
    return f"当前用户: {runtime.state['user_id']}"

result = agent.invoke({"messages": [HumanMessage("你好，我叫小明")], "user_id": "u_001"})
```

## 4. 访问 Store（长期记忆）

```python
from langgraph.store.memory import InMemoryStore

store = InMemoryStore()
store.put(("users",), "user123", {"name": "小明", "language": "中文"})

@tool
def get_user_profile(user_id: str, runtime: ToolRuntime) -> str:
    """获取用户的长期信息。"""
    info = runtime.store.get(("users",), user_id)
    return str(info.value) if info else "Unknown user"

agent = create_agent(model=llm, tools=[get_user_profile], store=store)
```

## 对照表

| | 存什么 | 生命周期 | 怎么用 |
| --- | --- | --- | --- |
| `context` | 一次调用的业务参数 | 单次 invoke | `context=UserContext(...)` |
| `state` | 一段会话的消息与字段 | 同一 thread_id | `checkpointer` |
| `store` | 跨会话的用户数据 | 永久（看存储） | `store.put/get` |
