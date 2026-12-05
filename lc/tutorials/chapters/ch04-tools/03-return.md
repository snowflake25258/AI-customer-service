# 03 · 返回类型与 return_direct

## 1. return_direct

```python
@tool(return_direct=True)
def open_browser(url: str) -> str:
    """当你需要打开浏览器访问某个网页时使用此工具。"""
    import webbrowser
    webbrowser.open(url)
    return f"已为您在默认浏览器中打开网页：{url}"
```

- `True`：工具结果**直接作为最终答案**，模型不再参与
- `False`（默认）：结果回传模型，由模型组织语言再回答

判断标准：工具的输出本身已经是「用户要的答案」→ `True`；还需要模型解释/总结 → `False`。

## 2. 用 Command 更新状态

工具想改 Agent 的状态（比如记下用户名），返回 `Command`：

```python
from typing import Annotated
from langchain.agents import AgentState
from langchain_core.messages import ToolMessage
from langchain_core.tools import InjectedToolCallId, tool
from langgraph.types import Command

class MyState(AgentState):
    user_name: str          # 自定义字段

@tool
def set_user_name(
    new_name: str,
    tool_call_id: Annotated[str, InjectedToolCallId],   # 框架注入
) -> Command:
    """把用户名设置为指定值。"""
    return Command(update={
        "user_name": new_name,
        "messages": [ToolMessage(f"已设置用户名{new_name}", tool_call_id=tool_call_id)],
    })

agent = create_agent(model=llm, tools=[set_user_name], state_schema=MyState)
result = agent.invoke({"messages": [HumanMessage("把用户名设置为 Alice")]})
print(result["user_name"])      # Alice
```

三个必要条件：

1. `state_schema` 里声明字段，否则更新会被丢掉
2. `Command.update` 里必须带一条 `ToolMessage`（每个 tool_call 都要有对应消息）
3. 需要 `tool_call_id` 时用 `InjectedToolCallId` 注解，框架自动注入

## 3. 消息流转

```
Human Message: 把用户名设置为 Alice
Ai Message: Tool Calls: set_user_name(new_name=Alice)
Tool Message: 已设置用户名Alice
Ai Message: 已将用户名设置为 Alice
```

如果工具设了 `return_direct=True`，最后那条 Ai Message 就不会出现。
