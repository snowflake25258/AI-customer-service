# Chapter 4 · 工具（Tools）

| 小节 | 内容 | 脚本 |
| --- | --- | --- |
| 01 | 用 `@tool` 定义工具、参数 schema | `scripts/ch04/define_tools.ipynb` |
| 02 | 工具报错与 `handle_tool_errors` | `scripts/ch04/errors.ipynb` |
| 03 | `return_direct` 直接返回 | `scripts/ch04/return_direct.ipynb` |
| 04 | 把 agent 当工具（subagent） | `scripts/ch04/subagent_as_tool.ipynb` |
| 05 | ToolRuntime 读取状态 | `scripts/ch04/toolruntime.ipynb` |

要点：

- 工具函数的 **docstring 就是给模型看的描述**，写清楚「什么时候用」
- 参数必须标注类型，框架据此生成 JSON Schema
- 工具返回值建议是字符串或可序列化结构
