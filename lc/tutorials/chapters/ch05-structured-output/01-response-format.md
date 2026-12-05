# 01 · response_format 用法

## 1. 核心机制

`create_agent` 自动处理结构化输出：设置 schema，模型生成的结构化数据被捕获、校验，存入状态的 `structured_response` 键。

```python
def create_agent(
    ...
    response_format: Union[
        ToolStrategy, ProviderStrategy, type, None
    ]
)
# ToolStrategy     用工具调用方式做结构化输出
# ProviderStrategy 用模型提供商原生的结构化输出
# type             直接传一个 schema 类型，比如 BaseModel、TypedDict、dataclass
# None             不启用结构化输出
```

## 2. 最简用法：直接传 schema 类型

```python
from pydantic import BaseModel, Field

class ContactInfo(BaseModel):
    """联系信息"""
    name: str = Field(description="姓名")
    email: str = Field(description="邮箱")
    phone: str = Field(description="电话")

agent = create_agent(model=llm, response_format=ContactInfo)
```

## 3. 运行后消息流会变

不再是普通文本回复，而是一次 `ContactInfo` 工具调用：

```
Human Message: 提取：张三, zhangsan@example.com, 13800138000
Ai Message : Tool Calls: ContactInfo(name=张三, email=…, phone=…)
Tool Message: Returning structured response: name='张三' email='…' phone='…'
```

## 4. 取结果

```python
result = agent.invoke({"messages": [{"role": "user", "content": "提取：张三, zhangsan@example.com, 13800138000"}]})
result["structured_response"]        # ContactInfo(name='张三', email='…', phone='…')
```

要点：结果**不在** `messages[-1]`，而在 `structured_response`，已经是 Pydantic 对象。
