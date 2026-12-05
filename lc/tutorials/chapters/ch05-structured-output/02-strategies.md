# 02 · 两种策略：ProviderStrategy vs ToolStrategy

## 1. 区别

| | ProviderStrategy（原生） | ToolStrategy（工具调用） |
| --- | --- | --- |
| 原理 | 把 JSON Schema 交给模型服务，走内置 structured outputs | 把 schema 包成一个「工具」，让模型 function calling 返回参数 |
| 可靠性 | 最高（服务端强约束） | 高（靠模型自觉，偶有偏差） |
| 兼容性 | 需要模型支持 | 几乎所有模型都支持 |
| 适用 | 支持的模型优先用 | 模型不支持原生时用 |

## 2. ProviderStrategy

```python
from langchain.agents.structured_output import ProviderStrategy

agent = create_agent(
    model=llm,
    response_format=ProviderStrategy(ProductReview),
)
```

## 3. ToolStrategy

```python
from langchain.agents.structured_output import ToolStrategy

agent = create_agent(
    model=llm,
    response_format=ToolStrategy(ProductReview),
)
```

本项目的 `qwen3.8-flash` 两种都能跑；`scripts/ch05/strategies.ipynb` 里各演示了一遍。

## 4. 生产上要加兜底

模型偶尔会不按 schema 返回（输出被截断、字段类型不符）。稳妥写法：

```python
def analyze_one_robust(comment: str) -> ProductReview:
    try:
        return analyze_one(comment)
    except Exception:
        return ProductReview(rating=0, sentiment="neutral", key_points=[])
```
