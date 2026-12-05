# 03 · 复杂 schema

## 1. 嵌套结构（类里套类）

```python
class Address(BaseModel):
    city: str = Field(description="城市")
    street: str = Field(description="街道")

class Person(BaseModel):
    name: str = Field(description="姓名")
    address: Address = Field(description="地址")
```

转成 JSON Schema 时是嵌套 `object`；模型返回后被还原成 **`Address` 实例**，不是 dict：

```python
person = result["structured_response"]
print(person)                 # name='张三' address=Address(city='北京市', street='…')
print(type(person.address))   # <class '__main__.Address'>
```

## 2. 列表与可选字段

```python
class Article(BaseModel):
    title: str
    tags: List[str]
    summary: Optional[str] = Field(default=None)
```

- `List[str]` → JSON Schema 的 `array`
- `Optional[str] = None` → 可以缺省；模型没给就是 `None`，不要用空字符串代替

## 3. Union 类型（多 schema 选择）

```python
class Refund(BaseModel):
    amount: float

class Complaint(BaseModel):
    reason: str

agent = create_agent(
    model=llm,
    response_format=ToolStrategy(Union[Refund, Complaint]),
)
```

| 输入 | 结果 |
| --- | --- |
| 我要退款 199 元 | `Refund(amount=199.0)` |
| 我要投诉菜品质量太差 | `Complaint(reason=…)` |
| 两件事说在一句话里 | 模型同时返回两个 → 框架报 `Model incorrectly returned multiple structured responses` → 重试后选一个 |

**实践建议**：Union 的成员越像，歧义越大。要么在提示词里明确「一次只处理一件事」，
要么拆成两个 agent。
