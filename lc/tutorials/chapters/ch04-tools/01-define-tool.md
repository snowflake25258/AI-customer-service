# 01 · 定义工具

## 最基础的形式

```python
from langchain.tools import tool

@tool
def search_database(query: str, limit: int = 10) -> str:
    """搜索客户数据库。

    Args:
        query: 搜索关键词
        limit: 返回结果数上限
    """
    return f"找到 {limit} 条关于 '{query}' 的结果"
```

三个属性值得记住：

| 属性 | 作用 |
| --- | --- |
| `.name` | 工具名，默认取函数名 |
| `.description` | 给模型看的说明，默认取 docstring |
| `.args` | 由类型标注自动生成的 JSON Schema |

> **docstring 就是提示词**。写清楚「什么时候用它」，模型才调得对。

## 自定义名称与描述

```python
@tool("web-search")
def search(query: str) -> str:
    """网页搜索"""
    return f"Results for: {query}"

@tool("add_method", description="add number")
def add(a: float, b: float) -> float:
    return a + b
```

`print(search.name)` → `web-search`；`print(add.description)` → `add number`。

## return_direct

```python
@tool(return_direct=True)
def open_browser(url: str) -> str:
    """当你需要打开浏览器访问某个网页时使用此工具。"""
    return f"已为您在默认浏览器中打开网页：{url}"
```

- `True`：工具输出直接作为最终答案，模型不再润色
- `False`（默认）：工具结果回传给模型，由模型组织语言

## 复杂参数：Pydantic schema

```python
from pydantic import BaseModel, Field
from typing import Literal

class WeatherInput(BaseModel):
    """Input for weather queries."""
    location: str = Field(description="City name, examples='合肥'")
    units: Literal["celsius", "fahrenheit"] = Field(default="celsius")

@tool(args_schema=WeatherInput)
def get_weather(location: str, units: str = "celsius") -> str:
    """Get current weather."""
    return f"Weather in {location}"
```

`Literal` 会被转成 `enum`，模型只能从这几种取值里选。

## 交给模型

```python
llm_with_tools = llm.bind_tools([get_weather])
response = llm_with_tools.invoke([HumanMessage("合肥现在天气怎么样？")])
response.pretty_print()          # 看 tool_calls
response.model_dump_json(indent=2, ensure_ascii=False)
```
