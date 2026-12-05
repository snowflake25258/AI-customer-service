# 01 · Agent 心智模型

```text
用户问题 → 模型 → 有 tool_calls?
                    ├─ 是 → 执行工具 → 结果回传 → 回到模型
                    └─ 否 → 输出最终答案
```

这个循环由 harness 自动完成，你只需要提供 **模型 + 工具 + 系统提示词**。

## 新版 vs 经典版

| 特性 | 经典版（0.x） | 新版（1.x） |
| --- | --- | --- |
| 核心入口 | `prompt | llm | parser` | `create_agent` |
| 定制方式 | Callbacks | Middleware |
| 记忆 | ConversationBufferMemory | checkpointer + store |
| 结构化输出 | PydanticOutputParser | `response_format` |

下一节 → 02 · 最小 Agent
