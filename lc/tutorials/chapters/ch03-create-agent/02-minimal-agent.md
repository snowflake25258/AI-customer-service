# 02 · 最小 Agent

接口：百炼 OpenAI 兼容模式 `https://dashscope.aliyuncs.com/compatible-mode/v1`
模型：`qwen3.8-flash`（本地 `.env` 里的 `DASHSCOPE_MODEL`）

```python
import os
from dotenv import load_dotenv
load_dotenv(override=True)

BASE_URL = os.getenv("DASHSCOPE_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1")
MODEL = os.getenv("DASHSCOPE_MODEL", "qwen3.8-flash")
API_KEY = os.getenv("DASHSCOPE_API_KEY")
```


```python
from langchain.agents import create_agent

def get_weather(city: str) -> str:
    """获取城市天气。"""
    return f"{city}今天晴，25°C"

agent = create_agent(
    model=llm,
    tools=[get_weather],
    system_prompt="你是乐于助人的助手。",
)

result = agent.invoke(
    {"messages": [{"role": "user", "content": "北京天气怎么样？"}]}
)
print(result["messages"][-1].content)
```

输出：`北京今天天气晴朗，气温约 25°C，比较舒适，适合户外活动。`
