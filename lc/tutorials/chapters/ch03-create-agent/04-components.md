# 04 · 三大组件与结构化输出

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
from pydantic import BaseModel
from langchain.agents import create_agent

class Answer(BaseModel):
    summary: str
    confidence: float

agent = create_agent(
    model=llm,
    tools=[search],
    system_prompt="你是乐于助人的助手。",
    response_format=Answer,
)
result = agent.invoke({"messages": [{"role": "user", "content": "总结一下 AI 趋势"}]})
print(result["structured_response"].summary)
print(result["structured_response"].confidence)
```

要点：

- `response_format` 会把 Pydantic 模型包成一个「Answer 工具」，强制模型按 schema 返回
- 结果在 `result["structured_response"]`，普通回复仍在 `result["messages"]`
