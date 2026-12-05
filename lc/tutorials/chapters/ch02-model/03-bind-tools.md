# 03 · 绑定工具（bind_tools）

```python
from langchain_core.tools import tool

@tool
def get_weather(city: str) -> str:
    """获取某个城市的天气。"""
    return f"{city}今天晴，25°C"

llm_with_tools = llm.bind_tools([get_weather])
resp = llm_with_tools.invoke("北京天气怎么样？")
print(resp.tool_calls)     # [{'name': 'get_weather', 'args': {'city': '北京'}, ...}]
```

判断逻辑：

```python
if resp.tool_calls:
    print("需要工具：", resp.tool_calls)
else:
    print("直接回答：", resp.content)
```

关系：`bind_tools` 是底层机制；新版 `create_agent` 会自动完成「调工具 → 执行 → 回传」的循环（第 3 章），
通常不需要手动 `bind_tools`，但理解它有助于懂 Agent 的原理。
