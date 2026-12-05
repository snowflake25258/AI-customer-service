# 导入必要的库
from openai import OpenAI  # 用于调用兼容 OpenAI API 的大模型服务（如阿里云百炼/Qwen）
from datetime import datetime  # 用于获取当前时间（示例中未直接使用，但可用于时间处理/记录日志）
import json  # 用于解析和生成 JSON（处理工具调用参数）
import os  # 用于读取环境变量（如 API Key，本例中直接写死）
import random  # 本例未使用，但可用于模拟数据（如天气）
from dotenv import load_dotenv

load_dotenv(override=True)

# 创建内存中的 SQLite 数据库
import sqlite3

conn = sqlite3.connect(":memory:")  # 使用内存数据库，程序结束自动销毁
cursor = conn.cursor()

# 定义数据库表结构
database_schema_string = """
CREATE TABLE orders (
    id INT PRIMARY KEY NOT NULL,    -- 主键
    student_id STR NOT NULL,        -- 学生ID（原应为 TEXT）
    paper_id STR NOT NULL,          -- 论文ID（原应为 TEXT）
    mark DECIMAL(10,3) NOT NULL,    -- 分数（SQLite 建议用 REAL）
    graduate_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP  -- 时间（SQLite 建议用 TEXT）
);
"""

cursor.execute(database_schema_string)

# 插入模拟数据（5 条学生成绩记录）
mock_data = [
    (1, "Tom", "A", 91.00, "2021-10-12"),
    (2, "Lucy", "B", 87.50, "2022-10-16"),
    (3, "Jack", "C", 90.25, "2023-10-17"),
    (4, "Pony", "B", 86.75, "2024-10-20"),
    (5, "Bob", "E", 55.00, "2025-10-28"),
]

# 逐条插入数据（使用参数化查询，防止 SQL 注入）
for record in mock_data:
    cursor.execute(
        """
        INSERT INTO orders (id, student_id, paper_id, mark, graduate_time)
        VALUES (?, ?, ?, ?, ?)
        """,
        record,
    )

# 提交事务，确保数据写入
conn.commit()

# 初始化 OpenAI 兼容客户端（实际调用阿里云百炼的 Qwen 模型）
client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    # 指定阿里云百炼的 OpenAI 兼容接口地址（北京地域）
    base_url=os.getenv("DASHSCOPE_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1"),
)

# 定义工具列表
tools = [
    {
        "type": "function",
        "function": {
            "name": "ask_database",  # 工具名称，必须与后续处理逻辑一致
            "description": (
                "Use this function to answer user questions about business. "
                "Output should be a fully formed SQL query."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": f"""
SQL query extracting info to answer the user's question.
SQL should be written using this database schema:
{database_schema_string}
The query should be returned in plain text, not in JSON.
The query should only contain grammars supported by SQLite.
""",
                    }
                },
                "required": ["query"],  # 必填参数
            },
        },
    }
]


def get_sql_completion(messages, model=None):
    """
    调用大模型，要求其通过 Function Calling 生成 SQL 查询。

    参数：
        messages: 对话历史（包含 system、user 消息）
        model: 使用的模型名称（默认取环境变量 DASHSCOPE_MODEL）

    返回：
        模型返回的 message 对象（可能包含 tool_calls）
    """
    response = client.chat.completions.create(
        model=model or os.getenv("DASHSCOPE_MODEL", "qwen3.8-flash"),
        messages=messages,
        temperature=0,  # 确保输出确定性（避免随机性）
        tools=tools,  # 提供工具列表，允许模型调用 ask_database
        tool_choice="auto",  # 由模型自动决定是否调用工具
    )
    return response.choices[0].message  # 返回模型生成的消息


# 定义工具函数：执行 SQL 查询并返回结果
def ask_database(query):
    """
    执行传入的 SQL 查询，并返回所有结果。
    注意：此函数不处理异常（生产环境应加 try-except）。
    """
    cursor.execute(query)
    return cursor.fetchall()
    # return cursor.fetchone()  # 如果只需要第一条记录，可使用 fetchone()
    # return cursor.fetchmany(10)  # 如果只需要前 10 条记录，可使用 fetchmany(10)


# 用于格式化打印 JSON 数据的辅助函数
def print_json(data):
    """
    打印传入的数据。
    - 如果是 Pydantic 模型（如 OpenAI 返回的消息对象），先转为 JSON 字典；
    - 如果是字典或列表，则用缩进格式打印；
    - 否则直接打印原始值。
    """
    # 如果 data 是 Pydantic 模型（如 response.message），调用 model_dump_json 转为 JSON 字符串
    if hasattr(data, "model_dump_json"):
        data = json.loads(data.model_dump_json())

    # 递归打印列表中的每个元素
    if isinstance(data, list):
        for item in data:
            print_json(item)
    # 格式化打印字典
    elif isinstance(data, dict):
        print(json.dumps(data, indent=4, ensure_ascii=False))
    else:
        print(data)


# ========== 主流程：用户提问 ==========

prompt = "哪个学生毕业时间最晚？在什么时候？"

# 初始化对话上下文
messages = [
    {"role": "system", "content": "基于 order 表回答用户问题"},
    {"role": "user", "content": prompt},
]

# 第一次调用模型，期望它生成 SQL 查询（通过 Function Calling）
response = get_sql_completion(messages)

# 确保 response.content 不为 None（某些模型在 function_call 时 content 为 null）
if response.content is None:
    response.content = ""

# 将模型的回复加入对话历史
messages.append(response)

# 打印模型的 Function Calling 请求
print("=====Function Calling=====")
print_json(response)

# 检查模型是否调用了工具
if response.tool_calls is not None:
    tool_call = response.tool_calls[0]  # 取第一个工具调用

    # 确认调用的是 ask_database
    if tool_call.function.name == "ask_database":
        # 解析工具参数（JSON 字符串）
        arguments = tool_call.function.arguments
        args = json.loads(arguments)
        print("=====Tool Arguments=====")
        print_json(args)

        # 打印生成的 SQL
        print("=====SQL=====")
        print(args["query"])

        # 执行 SQL 查询
        result = ask_database(args["query"])
        print("=====DB Records=====")
        print(result)

        # 将数据库查询结果作为工具返回，加入对话历史
        messages.append(
            {
                "tool_call_id": tool_call.id,  # 必须与调用时的 ID 一致
                "role": "tool",  # 角色必须是 "tool"
                "name": "ask_database",  # 工具名称
                "content": str(result),  # 查询结果（转为字符串）
            }
        )

        # 第二次调用模型，基于数据库结果生成自然语言回答
        response = get_sql_completion(messages)
        print("=====最终回复=====")
        print(response.content)

# 关闭数据库连接（可选，因为这是内存数据库）
conn.close()
