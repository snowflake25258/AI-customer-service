# 05 · RAG 连接真实数据库

> 脚本：`scripts/ch09/05-rag-database.ipynb`

把数据源从写死的列表换成真实 SQLite 库，并对比两条路线。

## 1. 建库（幂等）

建 `companies` 表（id/name/city/industry/note），插入 4 条合肥企业数据；
用 `if not os.path.exists(DB_PATH)` 保证重复运行不会重复插入。

## 2. 连接真实库

```python
from langchain_community.utilities import SQLDatabase

db = SQLDatabase.from_uri(f"sqlite:///{DB_PATH}")
print(db.get_usable_table_names())      # ['companies']
```

## 3. 行 → 文档（RAG 数据源换库）

```python
rows = ast.literal_eval(db.run("SELECT name, city, industry, note FROM companies", include_columns=True))
docs = [f"{r['name']}：位于{r['city']}，属于{r['industry']}行业。{r['note']}" for r in rows]
```

之后切分 → 向量化 → 检索，与 02 节完全一致。

## 4. 两条路线对比

| 路线 | 做法 | 优点 | 缺点 |
| --- | --- | --- | --- |
| A 向量检索 | 行转文档 → 向量库 → 语义检索 | 支持模糊描述 | 数字聚合弱 |
| B Text-to-SQL | 模型按表结构写 SQL → 执行 | 精确、可聚合 | 需要表结构、易写错 |

实测路线 B：

```
== 生成的 SQL ==
SELECT * FROM companies WHERE city = '合肥' AND industry = '半导体';

查询结果: [(3, '长鑫存储', '合肥', '半导体', 'DRAM 存储芯片设计与制造')]
```

## 5. 怎么选

- 「有哪些…」「介绍一下…」→ 路线 A
- 「多少个」「平均」「排序 Top N」→ 路线 B
- 生产常两者组合：先 SQL 精确筛，再用向量解释

## 6. 安全提醒

Text-to-SQL 必须只读账号 + 表白名单，并对生成 SQL 做校验（禁止 DROP/DELETE/UPDATE）。
