# 01 · 短期记忆（checkpointer）

## 1. 概念

同一个 `thread_id` 内的对话历史。LangGraph 用 **checkpointer** 把每步 State 存下来，
下次同 thread 调用自动带上——这就是「它记得我」。

| 实现 | 存储位置 | 进程重启后 | 适用 |
| --- | --- | --- | --- |
| `InMemorySaver` | 内存 | ❌ 丢 | 开发调试 |
| `SqliteSaver` | 本地 `.db` 文件 | ✅ 在 | 单机 |
| `PostgresSaver` | PostgreSQL | ✅ 在 | 生产、多实例 |
| `MySqlSaver` | MySQL | ✅ 在 | 已有 MySQL 时 |
| `MongoDBSaver` | MongoDB | ✅ 在 | 文档型 |

## 2. 内存版

```python
from langgraph.checkpoint.memory import InMemorySaver

agent = create_agent(model=llm, tools=[], checkpointer=InMemorySaver())
config = {"configurable": {"thread_id": "1"}}

r1 = agent.invoke({"messages": [{"role": "user", "content": "我叫小明"}]}, config)
r2 = agent.invoke({"messages": [{"role": "user", "content": "我叫什么？"}]}, config)
print(r2["messages"][-1].text)     # 你叫小明。
```

`thread_id` 相同 = 同一段会话；换一个就是新会话（记忆清零）。

## 3. 真·数据库版（本机已实测 PostgreSQL 17.2）

本机用 portable 版 PostgreSQL，装在 `D:\pg`，端口 **5433**（非默认 5432，避免冲突）：

```bat
D:\pg\pgsql\bin\initdb.exe -D D:\pg\data -U postgres -A trust
D:\pg\pgsql\bin\pg_ctl.exe -D D:\pg\data -o "-p 5433" -l D:\pg\postgres.log start
```

为方便使用，已生成两个快捷脚本：`D:\pg\启动Postgres.cmd`、`D:\pg\停止Postgres.cmd`。

依赖：

```bash
uv pip install "psycopg[binary]" langgraph-checkpoint-postgres
```

代码：

```python
from langgraph.checkpoint.postgres import PostgresSaver

DB_URI = "postgresql://postgres@127.0.0.1:5433/postgres?sslmode=disable"

with PostgresSaver.from_conn_string(DB_URI) as saver:
    saver.setup()                      # 自动建表，幂等
    agent = create_agent(model=llm, tools=[], checkpointer=saver)
    config = {"configurable": {"thread_id": "pg-demo-1"}}
    agent.invoke({"messages": [{"role": "user", "content": "我叫小明"}]}, config=config)
```

## 4. 四张表（`setup()` 自动创建）

| 表 | 作用 |
| --- | --- |
| `checkpoints` | 每个 thread 每一步的状态快照 |
| `checkpoint_blobs` | 大对象（序列化后的 channel 值） |
| `checkpoint_writes` | 待写入的中间结果 |
| `checkpoint_migrations` | 迁移版本记录 |

真实 SQL 查询：

```sql
SELECT table_name FROM information_schema.tables WHERE table_schema = 'public';
SELECT DISTINCT thread_id FROM checkpoints ORDER BY thread_id;
SELECT count(*) FROM checkpoints;
```

实测输出：4 张表齐全，`thread_id` 为 `['pg-demo-1']`，`checkpoints` 6 行；
再开一个新连接、新建 agent，同一个 `thread_id` 仍能续聊（「我们刚才聊到…」）；
换 `pg-demo-2` 则回答「我还不知道你的名字」。

## 5. 换库只改两行

| 数据库 | 安装 | 用法 |
| --- | --- | --- |
| PostgreSQL | `pip install "psycopg[binary]" langgraph-checkpoint-postgres` | `PostgresSaver.from_conn_string(uri)` |
| MySQL | `pip install langgraph-checkpoint-mysql` | `MySqlSaver.from_conn_string(uri)` |
| MongoDB | `pip install langgraph-checkpoint-mongodb` | `MongoDBSaver(...)` |
| SQLite | `pip install langgraph-checkpoint-sqlite` | `SqliteSaver.from_conn_string(path)` |

Agent 的业务代码一行都不用改。

## 6. 关键点

- 检查点在**每一步**都存，可以回溯 / 重放
- `thread_id` 是唯一索引，别用可预测的敏感信息
- 内存版进程结束就没了；生产必须落盘
- 数据库服务可以装在虚拟机里，用连接串指向它即可
