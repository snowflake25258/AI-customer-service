# 01 · 常用参数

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
resp = client.chat.completions.create(
    model=MODEL,
    messages=[{"role": "user", "content": "描述一个春暖花开的场景"}],
    temperature=1.9,      # [0,2]，越大越发散
    max_tokens=300,       # 输出上限
    top_p=0.9,            # 与 temperature 二选一调
)
```

| 参数 | 作用 | 建议 |
| --- | --- | --- |
| `temperature` | 随机性 | 抽取/分类用 0~0.3，创作 0.7~1.0 |
| `max_tokens` | 输出上限 | 按场景给够，避免被截断 |
| `top_p` | 核采样 | 一般不动，与 temperature 只调一个 |
| `presence_penalty` | 抑制重复话题 | [-2,2] |
| `repetition_penalty`（部分模型走 extra_body） | 抑制重复词 | 1.0~1.5 |
