# 05 · 内置中间件（下）：安全与扩展

> 注意：`SubAgentMiddleware` / `FilesystemMiddleware` 属于 `deepagents` 包，
> 不是 `langchain.agents.middleware` 的内置中间件。

## 1. PIIMiddleware：脱敏

| 参数 | 取值 |
| --- | --- |
| `pii_type` | `email` / `credit_card` / `ip` / `mac_address` / `url` |
| `strategy` | `block`（报错）/ `redact`（替换占位符，默认）/ `mask`（部分遮罩）/ `hash`（哈希） |
| `apply_to_input` | 默认 `True` |
| `apply_to_output` | 默认 `False` |
| `apply_to_tool_results` | 默认 `False` |

```python
pii_agent = create_agent(
    model=llm,
    tools=[echo],
    middleware=[PIIMiddleware("email", strategy="redact")],
)
```

用户输入「我的邮箱是 test@example.com」→ 模型看到的是 `[REDACTED_EMAIL]`，
回答里会说明「这是一个已脱敏的占位符」。

实测：

```
回答: 回显结果：
> 我的邮箱是 [REDACTED_EMAIL]
请注意：你消息中的邮箱地址显示为 `[REDACTED_EMAIL]`，它是一个已脱敏的占位符 …
```

## 2. 资源限制：防止跑飞

| 中间件 | 限制对象 | 关键参数 |
| --- | --- | --- |
| `ModelCallLimitMiddleware` | 模型调用次数 | `run_limit` / `thread_limit` / `exit_behavior` |
| `ToolCallLimitMiddleware` | 工具调用次数 | `run_limit` / `thread_limit` / `tool_name` |

- `run_limit`：单次 invoke 内最多调用几次
- `thread_limit`：整个会话（同 thread）累计最多几次
- `exit_behavior`：`end` 正常收尾 / `error` 抛异常（ToolCall 默认 `continue`，跳过后续调用）

```python
limited_agent = create_agent(
    model=llm,
    tools=[echo],
    middleware=[
        ModelCallLimitMiddleware(run_limit=3),
        ToolCallLimitMiddleware(run_limit=2),
    ],
)
```

## 3. HumanInTheLoopMiddleware：人工审批

需要 **checkpointer** 保存中断状态。命中 `interrupt_on` 的工具调用会暂停，
等待 `approve` / `edit` / `reject` 决策。

```python
hitl_agent = create_agent(
    model=llm,
    tools=[send_email],
    middleware=[HumanInTheLoopMiddleware(interrupt_on={"send_email": True})],
    checkpointer=InMemorySaver(),
)

config = {"configurable": {"thread_id": "hitl-demo-1"}}
result = hitl_agent.invoke(
    {"messages": [HumanMessage("请帮我给 alice@abc.com 发个邮件，内容是 明天开会")]},
    config=config,
)
print("是否中断:", "__interrupt__" in result)
```

中断后恢复：

```python
from langgraph.types import Command
resumed = hitl_agent.invoke(
    Command(resume={"decisions": [{"type": "approve"}]}),
    config=config,
)
```

拒绝用 `{"type": "reject", "message": "..."}`，编辑用 `{"type": "edit", "args": {...}}`。

## 4. 小结：安全三件套

| 需求 | 中间件 |
| --- | --- |
| 别让用户隐私进模型 | `PIIMiddleware` |
| 别让 Agent 无限循环烧钱 | `ModelCallLimitMiddleware` / `ToolCallLimitMiddleware` |
| 危险操作要人点头 | `HumanInTheLoopMiddleware` |
