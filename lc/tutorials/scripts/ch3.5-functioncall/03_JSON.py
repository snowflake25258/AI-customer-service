from openai import OpenAI   # 用于调用兼容 OpenAI API 的大模型服务（如阿里云百炼）
from datetime import datetime  # 用于获取当前时间（虽然代码中未直接使用，但可能用于扩展）
import json  # 用于解析和构造 JSON 数据（如工具参数）
import os  # 用于读取环境变量（如 API Key）
import random  # 用于模拟随机天气（演示用途）
from dotenv import load_dotenv

load_dotenv(override=True)

# 用 function call 的形式去生成 JSON 格式的数据，比直接使用提示词进行要求更有保障


def print_json(data):
    """
    打印参数。如果参数是有结构的（如字典或列表），则以格式化的 JSON 形式打印；
    否则，直接打印该值。
    """
    if hasattr(data, "model_dump_json"):
        data = json.loads(data.model_dump_json())
    if isinstance(data, list):
        for item in data:
            print_json(item)
    elif isinstance(data, dict):
        print(json.dumps(data, indent=4, ensure_ascii=False))
    else:
        print(data)


client = OpenAI(
    # 从环境变量中读取阿里云 DashScope 的 API Key
    # 注意：如果你没有设置环境变量 DASHSCOPE_API_KEY，
    # 可以手动替换为 api_key="sk-你的实际APIKey"
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    # 设置 API 的 base URL，指向阿里云百炼的兼容 OpenAI 接口
    # 当前使用的是【北京地域】的 endpoint
    # 如果你使用的是新加坡地域，请改为：
    # base_url="https://dashscope-intl.aliyuncs.com/compatible-mode/v1"
    base_url=os.getenv("DASHSCOPE_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1"),
)

MODEL = os.getenv("DASHSCOPE_MODEL", "qwen3.8-flash")

# 定义可用工具（函数）列表
tools = [
    {
        "type": "function",
        "function": {
            "name": "add_contact",
            "description": "添加联系人",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "联系人姓名"},
                    "address": {"type": "string", "description": "联系人地址"},
                    "tel": {"type": "string", "description": "联系人电话"},
                },
            },
        },
    },
]


def get_completion(messages, model=MODEL):
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0,
        tools=tools,
    )
    return response.choices[0].message


prompt = "帮我寄给xxx,地址是合肥市经开区英唐工业园,电话15156028147."

messages = [
    {"role": "system", "content": "你是一个联系人录入员。"},
    {"role": "user", "content": prompt},
]

response = get_completion(messages)
print("=====GPT回复====")
print(response)
print_json(response)

args = json.loads(response.tool_calls[0].function.arguments)
print("=====函数参数====")
print_json(args)
