# Chapter 8 · 中间件（Middleware）

Middleware 是 1.x 里替代「回调/钩子」的机制，能在 Agent 循环的关键节点插逻辑：

| 钩子 | 时机 |
| --- | --- |
| `before_model` | 调模型前（改提示词、裁剪历史） |
| `after_model` | 调模型后（审查输出） |
| `wrap_tool_call` | 工具执行前后（打日志、限流、重试） |

典型用途：上下文压缩、敏感词拦截、工具权限控制、统一日志。
