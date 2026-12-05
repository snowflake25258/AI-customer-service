# 01 · stream 传统 API（v2 事件格式）

## 1. 三种 stream_mode

| 模式 | 拿到什么 | 用途 |
| --- | --- | --- |
| `updates` | 每个节点执行完的完整增量 | 看流程、做进度 |
| `custom` | 工具里 `get_stream_writer()` 手写的进度 | 长任务进度条 |
| `messages` | 逐 token 的 `(token, metadata)` | 前端打字机 |

加 `version="v2"` 后，chunk 统一成：

```python
{"type": "updates" | "custom" | "messages", "data": {...}}
```

不加 v2 时是裸数据，多种模式合流时无法区分。

## 2. update mode

```python
for chunk in agent.stream({...}, stream_mode="updates", version="v2"):
    if chunk["type"] == "updates":
        for node_name, state_update in chunk["data"].items():
            print(f"节点 [{node_name}] 执行完毕")
            latest = state_update["messages"][-1]
            print(type(latest).__name__, latest.content)
```

典型顺序：`model`（发起工具调用）→ `tools`（返回结果）→ `model`（最终回答）。

## 3. custom mode

```python
from langgraph.config import get_stream_writer

def get_weather_graph(city: str) -> str:
    writer = get_stream_writer()
    writer(f"Looking up data for city: {city}")
    return f"It's always sunny in {city}!"
```

```python
for chunk in agent.stream({...}, stream_mode="custom", version="v2"):
    if chunk["type"] == "custom":
        print("[工具状态]:", chunk["data"])
```

输出：`[工具状态]: Looking up data for city: 北京`

## 4. messages mode

```python
for chunk in agent.stream({...}, stream_mode="messages", version="v2"):
    if chunk["type"] == "messages":
        token, metadata = chunk["data"]
        print(token.content_blocks, flush=True)
```

注意：`content_blocks` 会有很多空 `[]`（那些 chunk 没有可见文本），真正的内容块形如
`[{'type': 'text', 'text': '北京今天天气晴朗'}]`。

## 5. 三种模式结合

```python
for chunk in agent.stream({...}, stream_mode=["updates", "messages", "custom"], version="v2"):
    if chunk["type"] == "updates":   ...
    elif chunk["type"] == "custom":  ...
    elif chunk["type"] == "messages":
        token, metadata = chunk["data"]
        node = metadata.get("langgraph_node", "unknown")
        print(f"[{node}]", token.content_blocks, end="")
```

一条流里同时拿到「节点进度 + 工具状态 + 逐 token」，靠 `chunk["type"]` 分流。
