# Chapter 5 · 结构化输出

| 小节 | 内容 | 脚本 |
| --- | --- | --- |
| 01 | `with_structured_output` 基础 | `scripts/ch05/basic.ipynb` |
| 02 | 嵌套模型、列表、枚举 | `scripts/ch05/complex.ipynb` |

两种写法：

1. `llm.with_structured_output(Schema)` —— 直接拿 Pydantic 对象
2. `create_agent(..., response_format=Schema)` —— Agent 走完工具后给结构化结果

注意：部分思考模型不支持强制 `tool_choice`，需要 `extra_body={"thinking": {"type": "disabled"}}`。
