# 03 · 模型实例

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


`create_agent` 的 `model` 既可以是字符串（`"qwen3.8-flash"`），也可以是已经配置好的 `ChatOpenAI` 实例。

用实例的好处：

- 统一配置 `temperature` / `max_tokens`
- 需要 `extra_body`（如关闭 thinking）时只能走实例

```python
llm = ChatOpenAI(
    model=MODEL, api_key=API_KEY, base_url=BASE_URL,
    temperature=0,
    extra_body={"thinking": {"type": "disabled"}},   # 部分思考模型可用
)
```
