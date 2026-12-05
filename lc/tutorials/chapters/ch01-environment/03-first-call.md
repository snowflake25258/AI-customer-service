# 03 · 第一次调用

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
from openai import OpenAI

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)
resp = client.chat.completions.create(
    model=MODEL,
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "你是谁？"},
    ],
)
print(resp.choices[0].message.content)
```

返回结构：

| 字段 | 含义 |
| --- | --- |
| `id` | 本次回复唯一标识 |
| `choices[0].message.content` | 文本内容 |
| `choices[0].finish_reason` | stop / length / tool_calls |
| `usage` | prompt / completion / total tokens |
