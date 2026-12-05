# 06 · 中间件最佳实践

> 配套脚本：`06-best-practices.ipynb`

## 1. 顺序：洋葱式，由外到内

`middleware=[a, b]` 的执行顺序：

```
a.before → b.before → model → b.after → a.after
```

推荐层次（从外到内）：

| 顺序 | 层次 | 典型中间件 |
| --- | --- | --- |
| 1 | 限流限次 | `ModelCallLimitMiddleware` / `ToolCallLimitMiddleware` |
| 2 | 安全 | `PIIMiddleware` / `HumanInTheLoopMiddleware` |
| 3 | 容错 | `ToolRetryMiddleware` / `ModelFallbackMiddleware` |
| 4 | 上下文 | `SummarizationMiddleware` / `ContextEditingMiddleware` |
| 5 | 观测 | 自定义日志 / 计时 |

顺序反了会出现「先重试再限次」这种反直觉行为。

## 2. 单一职责 + 可组合

一个中间件只做一件事。「限次 + 重试 + 计时」拆成三个：

```python
composed = create_agent(
    model=llm,
    tools=[],
    middleware=[
        ModelCallLimitMiddleware(run_limit=5, exit_behavior="end"),
        ToolRetryMiddleware(max_retries=2),
        timing,
    ],
)
```

## 3. 无状态：别把会话数据放 `self`

```python
# ❌ 并发下 A 用户的对话会污染 B 用户
class Bad(AgentMiddleware):
    def before_model(self, state, runtime):
        self.last_user = state["messages"][-1].content

# ✅ 需要跨钩子共享，写进 graph state
class Good(AgentMiddleware):
    def before_model(self, state, runtime):
        return {"last_user": state["messages"][-1].content}
```

同一个 middleware 实例会被多个 thread 复用，`self` 是共享的。

## 4. jump_to 要谨慎

短路会跳过模型与工具，适合**鉴权、配额、明显不合规输入**。

不要在 `before_model` 里随手短路——模型可能正处在工具调用中间，跳走会留下没有 `ToolMessage` 的悬空 `tool_calls`。

```python
@before_agent(can_jump_to=["end"])      # 必须声明合法目标
def require_auth(state, runtime):
    if not state.get("authenticated"):
        return {"messages": [AIMessage(content="请先登录。")], "jump_to": "end"}
    return None
```

## 5. 异常策略

| 做法 | 效果 |
| --- | --- |
| 抛出去 | Agent 直接失败，用户看到报错 |
| `wrap_tool_call` 返回 `ToolMessage("工具出错: ...")` | 模型看到错误，可换方法重试 |
| 自动重试 N 次后兜底 | 适合网络抖动 |

生产上第三种最稳，但要设上限，避免把一次故障放大成风暴。

## 6. 自测清单

- [ ] 每个中间件只做一件事，能单独开关
- [ ] 顺序有注释说明为什么这么排
- [ ] 没有把状态存在 `self`
- [ ] 重试/限次都有上限
- [ ] `jump_to` 有 `can_jump_to` 声明
- [ ] 日志里带 `thread_id`，否则并发排查不了
