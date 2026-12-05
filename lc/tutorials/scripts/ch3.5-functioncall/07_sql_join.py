"""作业②：Function Calling + 多表连接查询 SQL，求「计算机专业的平均学分绩」。

运行：uv run 07_sql_join.py

平均学分绩 = Σ(成绩 × 学分) / Σ(学分)
"""

import json
import os
import sqlite3

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(override=True)

# ================= 1. 建库建表（按题目给的结构） =================
conn = sqlite3.connect(":memory:")
cursor = conn.cursor()

cursor.executescript("""
CREATE TABLE students (
    student_id TEXT PRIMARY KEY,
    name TEXT,
    major TEXT,
    grade INTEGER
);

CREATE TABLE courses (
    course_id TEXT PRIMARY KEY,
    course_name TEXT,
    credit REAL,
    teacher TEXT
);

CREATE TABLE scores (
    student_id TEXT,
    course_id TEXT,
    score REAL,
    FOREIGN KEY(student_id) REFERENCES students(student_id),
    FOREIGN KEY(course_id) REFERENCES courses(course_id)
);
""")

students = [
    ("2023001", "张三",   "计算机科学", 2023),
    ("2023002", "李四",   "计算机科学", 2023),
    ("2023003", "王五",   "软件工程",   2023),
    ("2023004", "赵六",   "软件工程",   2023),
    ("2023005", "孙七",   "人工智能",   2023),
    ("2023006", "周八",   "人工智能",   2023),
    ("2022001", "吴九",   "计算机科学", 2022),
    ("2022002", "郑十",   "软件工程",   2022),
    ("2022003", "陈十一", "人工智能",   2022),
    ("2022004", "林十二", "计算机科学", 2022),
]

courses = [
    ("CS101", "Python程序设计", 3.0, "张教授"),
    ("CS102", "数据结构",       4.0, "李教授"),
    ("CS103", "操作系统",       3.5, "王教授"),
    ("CS104", "计算机网络",     3.0, "赵教授"),
    ("AI101", "机器学习",       3.5, "孙教授"),
    ("AI102", "深度学习",       3.0, "周教授"),
    ("SE101", "软件工程导论",   2.5, "吴教授"),
    ("SE102", "软件测试",       2.0, "郑教授"),
]

scores = [
    # 张三
    ("2023001", "CS101", 92.0), ("2023001", "CS102", 88.5), ("2023001", "AI101", 95.0),
    # 李四
    ("2023002", "CS101", 78.0), ("2023002", "CS102", 82.0), ("2023002", "CS103", 0.0),
    # 王五
    ("2023003", "SE101", 88.0), ("2023003", "SE102", 91.0), ("2023003", "CS101", 76.0),
    # 赵六
    ("2023004", "SE101", 85.0), ("2023004", "SE102", 89.5), ("2023004", "CS103", 72.0),
    # 孙七
    ("2023005", "AI101", 96.0), ("2023005", "AI102", 93.0), ("2023005", "CS101", 88.0),
    # 周八
    ("2023006", "AI101", 70.0), ("2023006", "AI102", 65.0), ("2023006", "CS102", 0.0),
    # 吴九
    ("2022001", "CS101", 90.0), ("2022001", "CS102", 87.0), ("2022001", "CS103", 85.0),
    # 郑十
    ("2022002", "SE101", 92.0), ("2022002", "SE102", 88.0), ("2022002", "CS104", 79.0),
    # 陈十一
    ("2022003", "AI101", 94.0), ("2022003", "AI102", 91.0), ("2022003", "CS101", 86.0),
    # 林十二
    ("2022004", "CS101", 0.0), ("2022004", "CS102", 83.0), ("2022004", "CS103", 77.0),
]

cursor.executemany("INSERT INTO students VALUES (?,?,?,?)", students)
cursor.executemany("INSERT INTO courses VALUES (?,?,?,?)", courses)
cursor.executemany("INSERT INTO scores VALUES (?,?,?)", scores)
conn.commit()

print("=" * 64)
print("数据库就绪")
for t in ["students", "courses", "scores"]:
    n = cursor.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    print(f"  {t:10} {n} 行")
print("=" * 64)

# 先自己用 SQL 算一遍，方便后面核对模型算得对不对
truth = cursor.execute("""
SELECT SUM(s.score * c.credit) / SUM(c.credit)
FROM students st
JOIN scores s ON s.student_id = st.student_id
JOIN courses c ON c.course_id = s.course_id
WHERE st.major LIKE '%计算机%'
""").fetchone()[0]
print(f"[标准答案] 计算机专业平均学分绩 = {truth:.4f}")
print("=" * 64)

# ================= 2. 给模型的 schema 说明 =================
DATABASE_SCHEMA = """
表 students（学生）：
  student_id TEXT 主键  学号
  name       TEXT       姓名
  major      TEXT       专业（如 计算机科学与技术、软件工程）
  grade      INTEGER    年级

表 courses（课程）：
  course_id   TEXT 主键  课程号
  course_name TEXT       课程名
  credit      REAL       学分
  teacher     TEXT       任课教师

表 scores（成绩）：
  student_id TEXT  学号（外键 → students.student_id）
  course_id  TEXT  课程号（外键 → courses.course_id）
  score      REAL  成绩（百分制）

三表关系：scores.student_id = students.student_id，scores.course_id = courses.course_id
平均学分绩 = Σ(score × credit) / Σ(credit)
"""

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url=os.getenv("DASHSCOPE_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1"),
)
MODEL = os.getenv("DASHSCOPE_MODEL", "qwen3.8-flash")

tools = [
    {
        "type": "function",
        "function": {
            "name": "ask_database",
            "description": (
                "用 SQLite 查询数据库来回答问题。表结构如下：\n"
                f"{DATABASE_SCHEMA}\n"
                "要求：必须自己写多表 JOIN 的 SQL，一次查询算出最终结果，不要把明细拉回来再算。"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "SQLite 查询语句（需要 JOIN 三张表）"}
                },
                "required": ["query"],
            },
        },
    }
]


def ask_database(query: str):
    try:
        return cursor.execute(query).fetchall()
    except Exception as exc:  # 把错误回传给模型，让它自己改 SQL
        return f"SQL 执行失败：{type(exc).__name__}: {exc}"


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


def get_completion(messages, model=MODEL, force_tool=False):
    kwargs = dict(model=model, messages=messages, temperature=0, tools=tools)
    if force_tool:
        kwargs["tool_choice"] = {"type": "function", "function": {"name": "ask_database"}}
    return client.chat.completions.create(**kwargs).choices[0].message


# ================= 3. 主流程 =================
prompt = "计算机专业的平均学分绩是多少？"

messages = [
    {
        "role": "system",
        "content": "你是数据库分析助手。必须调用 ask_database 工具查库，用一条 JOIN SQL 算出最终数值。",
    },
    {"role": "user", "content": prompt},
]

print("问题：", prompt)
print("=" * 64)

response = get_completion(messages)
if not response.tool_calls:
    # 模型没调工具就重试一次，强制它调用
    print("（模型第一轮没调工具，强制重试）")
    response = get_completion(messages, force_tool=True)

if response.content is None:
    response.content = ""
messages.append(response)

round_no = 0
while response.tool_calls:
    round_no += 1
    for tc in response.tool_calls:
        args = json.loads(tc.function.arguments)
        print(f"[第{round_no}轮] 模型生成的 SQL：")
        print_json(args)

        result = ask_database(args["query"])
        print("查询结果：", result)
        print("-" * 64)

        messages.append(
            {
                "role": "tool",
                "tool_call_id": tc.id,
                "name": tc.function.name,
                "content": str(result),
            }
        )

    response = get_completion(messages)
    if response.content is None:
        response.content = ""
    messages.append(response)

print("=====最终回复=====")
print(response.content)
print("=" * 64)
print(f"[核对] 标准答案 {truth:.4f}，模型查库得到 {result}")
