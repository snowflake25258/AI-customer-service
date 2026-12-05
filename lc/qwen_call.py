"""用百炼（阿里云 DashScope）的 OpenAI 兼容接口调用 Qwen —— 免费额度即可。

前置：先运行 set_dashscope_key.ps1 配置好 DASHSCOPE_API_KEY（用户级永久），
      然后在**新开的**终端里运行本脚本。

用法：
    uv run qwen_call.py
    uv run qwen_call.py "用一句话解释什么是 RAG"
"""

import os
import sys

from dotenv import load_dotenv
from openai import OpenAI

BASE_URL = os.getenv("DASHSCOPE_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1")
DEFAULT_MODEL = os.getenv("DASHSCOPE_MODEL", "qwen-plus")


def mask(key: str) -> str:
    if not key:
        return "(未设置)"
    return key[:10] + "*" * 9


def main() -> int:
    load_dotenv()  # 允许用项目里的 .env 覆盖
    api_key = os.getenv("DASHSCOPE_API_KEY", "").strip()
    model = os.getenv("DASHSCOPE_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL

    print("=" * 60)
    print("百炼 Qwen 调用测试（OpenAI 兼容模式）")
    print("=" * 60)
    print(f"接口地址 : {BASE_URL}")
    print(f"模型     : {model}")
    print(f"API Key  : {mask(api_key)}")
    print("-" * 60)

    if not api_key:
        print("没有读到 DASHSCOPE_API_KEY。")
        print("解决：运行 set_dashscope_key.ps1，然后重开终端再试。")
        return 1

    question = sys.argv[1] if len(sys.argv) > 1 else "你是谁？用中文一句话回答。"
    client = OpenAI(api_key=api_key, base_url=BASE_URL)

    try:
        completion = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "你是一个简洁的中文助手，回答不超过 60 字。"},
                {"role": "user", "content": question},
            ],
            temperature=0.3,
        )
    except Exception as exc:  # noqa: BLE001
        print(f"调用失败：{type(exc).__name__}: {exc}")
        print("常见原因：Key 错/过期（401）、模型名不对（400）、免费额度用完（403/429）")
        return 1

    msg = completion.choices[0].message
    print(f"问：{question}")
    print(f"答：{msg.content}")
    print("-" * 60)
    print(f"role             : {msg.role}")
    print(f"reasoning_content: {getattr(msg, 'reasoning_content', None)}")
    print(f"usage            : {completion.usage}")
    print("=" * 60)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
