# 04 · 内置中间件（上）：容错与上下文

| 中间件 | 一句话 |
| --- | --- |
| `ModelRetryMiddleware` | 模型调用失败自动重试 |
| `ToolRetryMiddleware` | 工具调用失败自动重试 |
| `ToolErrorMiddleware` | 工具异常转 ToolMessage（Agent 不崩） |
| `SummarizationMiddleware` | 上下文过长自动压缩 |

## 1. 重试类：参数一致

| 参数 | 默认 | 含义 |
| --- | --- | --- |
| `max_retries` | 2 | 最多重试几次 |
| `backoff_factor` | 2.0 | 退避倍数 |
| `initial_delay` | 1.0 | 首次延迟（秒） |
| `max_delay` | 60 | 最大延迟 |
| `jitter` | True | 是否加随机抖动（防雪崩） |

```python
agent = create_agent(
    model=llm,
    tools=[flaky_search],
    middleware=[
        ModelRetryMiddleware(max_retries=3),
        ToolRetryMiddleware(max_retries=2, initial_delay=0.1, jitter=False),
    ],
)
```

调试技巧：把工具写成「第一次必失败」，才能观察到重试：

```python
attempts = {"n": 0}

@tool
def flaky_search(query: str) -> str:
    """搜索信息（第一次调用会失败）。"""
    attempts["n"] += 1
    if attempts["n"] == 1:
        raise RuntimeError("模拟首次调用失败")
    return f"关于「{query}」的搜索结果"
```

实测 `工具实际调用次数: 2`，说明重试生效。

## 2. ToolErrorMiddleware：异常转消息

把工具异常转成模型可读的 `ToolMessage`，避免整个 Agent 崩溃。
与 Retry 搭配时，**Retry 放内层（列表靠后），Error 放外层**。

```python
safe_agent = create_agent(
    model=llm,
    tools=[divide],
    middleware=[
        ToolErrorMiddleware(on_error=lambda exc, req: f"工具 {req.tool_call['name']} 出错：{exc}"),
        ToolRetryMiddleware(max_retries=1, initial_delay=0.1, jitter=False),
    ],
)
```

> **踩坑**：`ToolErrorMiddleware()` 不传 `on_error` 会直接报
> `ValueError: ToolErrorMiddleware requires 'on_error' and/or 'aon_error'`。
> 老师课上就报了这条，必须传同步的 `on_error`（异步用 `aon_error`）。

## 3. SummarizationMiddleware：压缩历史

```python
SummarizationMiddleware(
    model=llm,
    trigger=("tokens", 4000),     # token 超阈值触发
    keep=("messages", 20),        # 保留最近 20 条
)
```

实际项目常配合 checkpointer 使用；只配不触发时，它不影响短对话。
