# 02 · stream_events 事件流（v3）

## 1. 和传统 stream() 的区别

| 能力 | 传统 `stream()` | `stream_events`（v3） |
| --- | --- | --- |
| 取文本 | 解包 + 手动区分 | `run.messages` / `message.text` |
| 取工具调用 | 混在 messages 里手动解析 | `run.tool_calls` 独立迭代器 |
| 取思维链 | 拿不到 | `message.reasoning` |
| 取完整消息 | 手动拼接 token | `message.output` / `stream.output` |
| 按时间线交错 | 手动排序 | `interleave(...)` |

```python
stream = agent.stream_events({"messages": [...]}, version="v3")
```

返回 `GraphRunStream`，上面挂着 `tool_calls` / `messages` / `values` / `output` / `interleave` 等投影。

## 2. 价值 1：独立迭代器

```python
for call in stream.tool_calls:
    print(f"[工具调用] {call.tool_name}({call.input})")
    print(f"[工具结果] {call.output}")
```

不用 `if chunk["type"] == ...` 手动分流。

> 注意：`call.output` 在工具还没跑完时是 `None`（消费顺序问题），要拿结果用 `item.output_deltas` + `item.completed`。

## 3. 价值 2：类型化消息投影

```python
for message in stream.messages:
    for token in message.text:          # 正文 token
        print(token, end="", flush=True)

print(stream.output["messages"][-1].text)   # 完整文本（.content 在 qwen 下是 blocks 列表）
```

## 4. 价值 3：思维链单独拎出

```python
for message in stream.messages:
    for token in message.reasoning:     # CoT
        print(f"[思考] {token}", end="")
    for token in message.text:
        print(token, end="")
```

前提：模型要吐思维链（DeepSeek-R1 等）。**qwen3.8-flash 在兼容模式下不返回 CoT**，这里会是 0 个 token。

## 5. 价值 4：交错消费

```python
for kind, item in stream.interleave("messages", "tool_calls"):
    if kind == "messages":
        for token in item.text:
            print(token, end="")
    elif kind == "tool_calls":
        print(f"\n  ↳ [工具调用] {item.tool_name}({item.input})")
```

多工具场景下能原样还原「模型说一句 → 调工具 → 再说一句 → 再调工具」的时间线，
适合做聊天 UI。

## 6. 实测输出（合肥/北京例子）

```
 ↳ [工具调用] get_weather2({'city': '北京'})
 ↳ [工具调用] get_weather2({'city': '上海'})
 ↳ [工具调用] get_air_quality({'city': '北京'})
 ↳ [工具调用] get_air_quality({'city': '上海'})
北京：晴，25°C；空气质量为良，AQI 82。
上海：小雨，22°C；空气质量为优，AQI 45。
```
