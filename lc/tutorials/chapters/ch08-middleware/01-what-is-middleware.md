# 01 · 什么是中间件

> 配套脚本：`01-what-is.ipynb`

本节建立心智模型：Middleware 是定制 Agent 行为的核心原语，在 Agent 循环的固定时点插入逻辑。

## 1. 为什么需要 Middleware

`create_agent` 的最小用法只有三个参数：`model` / `tools` / `system_prompt`。但真实项目需要更多能力：

| 需求 | 没有 Middleware 时 | 有 Middleware 时 |
| --- | --- | --- |
| 记录每次模型调用 | 自己包一层模型 | `before_model` 钩子打日志 |
| 上下文过长自动压缩 | 手动截断消息 | `SummarizationMiddleware` |
| 工具失败自动重试 | 在工具函数里写 try | `ToolRetryMiddleware` |
| 敏感信息脱敏 | 每个工具里判断 | `PIIMiddleware` |
| 危险操作人工审批 | 自己实现中断 | `HumanInTheLoopMiddleware` |

Middleware 把「横切关注点」从业务逻辑里剥离开，就像 Web 框架里的中间件：鉴权、日志、限流不写进每个路由，而是统一挂在请求链路上。

## 2. Middleware 是什么

三个特征：

1. **单一职责** —— 每个中间件只处理一件事
2. **定时挂钩** —— 在 Agent 循环的恰当时机执行
3. **自由组合** —— 多个中间件按列表顺序叠加

```python
agent = create_agent(
    model=llm,
    tools=[...],
    middleware=[mw1, mw2],     # 按顺序：mw1 外层，mw2 内层
)
```

## 3. 最小对比实验

```python
# 裸 Agent
bare_agent = create_agent(model=llm, tools=[])

# 加两个钩子
@before_model
def log_before(state, runtime):
    print(f"[before_model] 当前 {len(state['messages'])} 条消息")
    return None

@after_model
def log_after(state, runtime):
    print(f"[after_model] 模型返回：{state['messages'][-1].content[:60]}")
    return None

instrumented = create_agent(model=llm, tools=[], middleware=[log_before, log_after])
```

执行顺序：

```
before_model → 调用模型 → after_model → 返回
```

中间件不改变最终答案，只插入可观测性——这就是「单一职责」。
