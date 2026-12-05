# 03 · 自定义钩子：wrap

`wrap_model_call` / `wrap_tool_call` 把整个调用**包起来**：拿到 `handler`，可在调用前后做事，
还能改写入参（换模型、换工具、加超时、加重试）。

| 钩子 | 拿到 | 能做 |
| --- | --- | --- |
| `wrap_model_call` | `request`（messages/tools/model）+ `handler` | 重试、降级、动态改工具 |
| `wrap_tool_call` | `request.tool_call`（name/args/id）+ `handler` | 监控、拦截、异常兜底 |

## 1. wrap_model_call：日志与重试

```python
@wrap_model_call
def log_and_retry(request, handler):
    try:
        return handler(request)
    except Exception as e:
        print(f"失败：{e}，重试一次")
        return handler(request)
```

## 2. wrap_tool_call：拦截工具

```python
@wrap_tool_call
def monitor_tool(request, handler):
    call = request.tool_call
    print(f"工具={call['name']} 参数={call['args']}")
    result = handler(request)
    print(f"工具返回={result.content}")
    return result
```

## 3. wrap_tool_call：异常转 ToolMessage

工具抛异常时默认会让整个 Agent 流程中断。用 `wrap_tool_call` 捕获异常，
转成一个正常的 `ToolMessage` 回传给模型，让对话继续：

```python
from langchain.messages import ToolMessage

@tool
def get_stock_price(code: str) -> str:
    """查询股票实时价格。"""
    raise ValueError(f"找不到股票代码 {code}")

@wrap_tool_call
def guard_tool(request, handler):
    call = request.tool_call
    try:
        return handler(request)
    except Exception as e:
        print(f"[guard_tool] 工具 {call['name']} 抛异常: {e}")
        return ToolMessage(content=f"工具出错: {e}", tool_call_id=call["id"])
```

实测输出：

```
[guard_tool] 工具 get_stock_price 抛异常: 找不到股票代码 999999
最终回答: 抱歉，未能查询到该代码的价格 —— 系统返回：找不到股票代码 999999。
          可能的原因：1. 该代码不是标准个股代码 …
```

模型拿到了错误信息，还能给出合理解释——这就是「异常转消息」的价值。

## 4. request.override：不改原请求

`request.override(...)` 返回修改后的**副本**，用于动态替换系统提示、工具列表等，不污染原请求。

```python
@wrap_model_call
def select_tools(request, handler):
    before = [t.name for t in request.tools]
    tools = [t for t in request.tools if t.name.startswith("read_")]
    print(f"[override] 工具 {before} -> {[t.name for t in tools]}")
    return handler(request.override(tools=tools))
```

实测：`['read_file', 'write_file'] -> ['read_file']`，模型只能看到 `read_file`。
