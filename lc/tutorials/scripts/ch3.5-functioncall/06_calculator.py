"""作业①：用 Function Calling 实现加减乘除计算器，让模型自己决定调哪几个工具。

运行：uv run 06_calculator.py
"""

import json
import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(override=True)

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url=os.getenv("DASHSCOPE_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1"),
)
MODEL = os.getenv("DASHSCOPE_MODEL", "qwen3.8-flash")


# ---------------- 1. 四个工具的真实实现 ----------------
def add(a: float, b: float) -> float:
    return a + b


def subtract(a: float, b: float) -> float:
    return a - b


def multiply(a: float, b: float) -> float:
    return a * b


def divide(a: float, b: float) -> float:
    if b == 0:
        raise ValueError("除数不能为 0")
    return a / b


FUNCS = {"add": add, "subtract": subtract, "multiply": multiply, "divide": divide}


# ---------------- 2. 工具 schema（给模型看的） ----------------
def _schema(name: str, desc: str) -> dict:
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": desc,
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {"type": "number", "description": "第一个数"},
                    "b": {"type": "number", "description": "第二个数"},
                },
                "required": ["a", "b"],
            },
        },
    }


tools = [
    _schema("add", "加法：计算 a + b"),
    _schema("subtract", "减法：计算 a - b"),
    _schema("multiply", "乘法：计算 a * b"),
    _schema("divide", "除法：计算 a / b（b 不能为 0）"),
]


def print_json(data):
    if hasattr(data, "model_dump_json"):
        data = json.loads(data.model_dump_json())
    if isinstance(data, list):
        for item in data:
            print_json(item)
    elif isinstance(data, dict):
        print(json.dumps(data, indent=4, ensure_ascii=False))
    else:
        print(data)


def get_completion(messages, model=MODEL):
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0,
        tools=tools,
        # 关键：auto = 由模型自己决定调不调、调哪几个
        tool_choice="auto",
    )
    return response.choices[0].message


def run(prompt: str, max_rounds: int = 6):
    print("■ 问题：", prompt)

    messages = [
        {"role": "system", "content": "你是一个计算器助手。遇到算式必须调用工具，不要自己心算。可以多步调用。"},
        {"role": "user", "content": prompt},
    ]

    response = get_completion(messages)
    if response.content is None:
        response.content = ""
    messages.append(response)

    round_no = 0
    while response.tool_calls:
        round_no += 1
        if round_no > max_rounds:
            print("超过最大轮数，停止")
            break

        for tc in response.tool_calls:
            name = tc.function.name
            args = json.loads(tc.function.arguments)
            print(f"[第{round_no}轮] 模型调用：{name}({args})")

            try:
                result = FUNCS[name](**args)
                print(f"          工具返回：{result}")
                content = str(result)
            except Exception as exc:  # 工具报错也回传给模型，让它自己处理
                content = f"工具执行失败：{type(exc).__name__}: {exc}"
                print(f"          {content}")

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "name": name,
                    "content": content,
                }
            )

        response = get_completion(messages)
        if response.content is None:
            response.content = ""
        messages.append(response)

    print("⇒ 最终答案：", response.content.strip())
    print(f"（本轮共 {round_no} 轮工具调用）")


if __name__ == "__main__":
    # 单步
    run("帮我算一下 128 + 372 等于多少？")
    # 需要连续调多个工具（模型自己拆步骤）
    run("先算 15 乘以 8，再把结果减去 20，最后除以 4，结果是多少？")
    # 需要同一个工具调两次再组合
    run("计算 (36 + 64) / (7 - 2) 的值")
