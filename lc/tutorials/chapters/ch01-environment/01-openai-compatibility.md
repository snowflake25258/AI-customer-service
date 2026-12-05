# 01 · OpenAI 兼容接口

阿里云百炼、DeepSeek、智谱、Moonshot 等厂商都提供「OpenAI 兼容」端点：
请求路径、鉴权头、返回 JSON 结构都和 OpenAI 一致，只是 `base_url` 和 `model` 不同。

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


| 厂商 | base_url | 模型示例 |
| --- | --- | --- |
| 百炼 DashScope | `https://dashscope.aliyuncs.com/compatible-mode/v1` | qwen3.8-flash / qwen3.8-max / qwen-plus |
| DeepSeek | `https://api.deepseek.com` | deepseek-chat / deepseek-flash |

结论：只要改写 `base_url` 和目标模型名，代码不用动。
