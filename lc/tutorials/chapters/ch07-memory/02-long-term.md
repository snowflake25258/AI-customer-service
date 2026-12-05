# 02 · 长期记忆：store

`store` 是跨会话、跨 thread 的长期记忆，按 `namespace + key` 组织。本节把增删改查全过一遍。

```python
from langgraph.store.memory import InMemoryStore
store = InMemoryStore()
```

## 1. 保存格式要求

`value` **必须是字典**（JSON 可序列化）；`namespace` 是**非空字符串元组**，标签不含句点，根标签不能是 `langgraph`。

```python
store.put(("users",), "user_123", {"name": "张三", "language": "中文", "age": 20})   # ✅
```

| 错误写法 | 报错 |
| --- | --- |
| `put(("users",), "u", "张三")` | `ValueError: dictionary update sequence element #0 has length 1; 2 is required` |
| `put((), "x", {"a": 1})` | `InvalidNamespaceError: Namespace cannot be empty.` |
| `put(("user.123",), "x", {"a": 1})` | `InvalidNamespaceError: Invalid namespace label 'user.123'` |
| `put(("langgraph",), "x", {"a": 1})` | `InvalidNamespaceError: Root label for namespace cannot be "langgraph".` |

## 2. 读取 get

`get` 返回 `Item` 对象，不存在返回 `None`。

| 属性 | 内容 |
| --- | --- |
| `value` | 存入的字典 |
| `key` | 键 |
| `namespace` | 命名空间元组 |
| `created_at` / `updated_at` | 创建 / 更新时间 |

```python
item = store.get(("users",), "user_123")
print(item.value, item.key, item.namespace, item.created_at)
print(store.get(("users",), "not_exist"))     # None
```

## 3. 修改（读改写回）

**`put` 是整条覆盖**，会丢掉没写的字段：

```python
store.put(("users",), "user_123", {"name": "张三"})
store.get(("users",), "user_123").value      # {'name': '张三'}  ← language/age 没了
```

改字段的正确姿势：

```python
item = store.get(("users",), "user_123")
data = dict(item.value)
data["language"] = "英文"
store.put(("users",), "user_123", data)
```

## 4. 搜索 search（结构化 filter）

```python
# 精确匹配
for r in store.search(("users",), filter={"language": "中文"}):
    print(r.key, r.value)

# 比较运算
for r in store.search(("users",), filter={"age": {"$gte": 18}}):
    print(r.key, r.value)
```

> 坑：`$gte` 比较要求该 namespace 里**每条记录都有这个字段**，否则会报
> `TypeError: float() argument must be ... not 'NoneType'`。

## 5. 删除与命名空间

```python
store.delete(("users",), "user_456")
store.get(("users",), "user_456")      # None
store.list_namespaces()                # [('users',), ('users1',), ('users2',)]
```

## 6. 在工具里读写 store

```python
@tool
def get_user_info(runtime: ToolRuntime[UserContext]) -> str:
    info = runtime.store.get(("users",), runtime.context.user_id)
    return str(info.value) if info else "Unknown user"

@tool
def save_user_info(name: str, language: str, age: int, runtime: ToolRuntime[UserContext]) -> str:
    runtime.store.put(("users",), runtime.context.user_id,
                      {"name": name, "language": language, "age": age})
    return "已保存"

agent = create_agent(model=llm, tools=[get_user_info, save_user_info],
                     context_schema=UserContext, store=store)
```

模型只看到 `name` / `language` / `age`，`store` 与 `user_id` 都从 `runtime` 取。

## 7. 小结

| 要点 | 说明 |
| --- | --- |
| value 格式 | 必须是字典，值 JSON 可序列化 |
| namespace | 非空元组，标签不含 `.`、根标签非 `langgraph` |
| put 语义 | **整条覆盖**，改字段要读改写回 |
| 读/改/删 | `get` / `put` / `delete` |
| 搜索 | `search(namespace, filter={...})`，支持 `$gte` 等比较 |
| 作用域 | 跨 thread、跨会话；换 thread_id 也读得到 |

## 8. 语义检索（向量）

`search(filter=...)` 是精确匹配；要做「意思相近就能搜到」，得用 **向量检索**：

```python
client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

def embed(texts: list[str]) -> list[list[float]]:
    resp = client.embeddings.create(model="text-embedding-v3", input=texts)   # 1024 维
    return [d.embedding for d in resp.data]

store = InMemoryStore(index={"dims": 1024, "embed": embed, "fields": ["text"]})

store.put(("memories",), "m1", {"text": "《三体》是刘慈欣写的硬科幻，讲宇宙文明与三体世界"})
store.put(("memories",), "m2", {"text": "《万历十五年》讲明朝历史"})

for r in store.search(("memories",), query="想看点关于宇宙和外星文明的故事", limit=2):
    print(r.score, r.value["text"])
```

实测：查询「宇宙和外星文明」→《三体》0.6383、《银河帝国：基地》0.6140 排前两名，
字面上一个共同关键词都没有，纯靠语义。

**生产环境**用真正的向量库（pgvector / Milvus / Qdrant）：

```sql
CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE memories (
    id bigserial PRIMARY KEY,
    user_id text NOT NULL,
    text text NOT NULL,
    embedding vector(1024)
);
CREATE INDEX ON memories USING hnsw (embedding vector_cosine_ops);
```

查询用 `ORDER BY embedding <=> $1 LIMIT 3`（`<=>` 是余弦距离）。
