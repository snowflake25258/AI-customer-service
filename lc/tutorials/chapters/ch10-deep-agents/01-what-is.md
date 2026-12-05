# 01 · 什么是 Deep Agents

> 本节讲 LangChain 生态的三层定位。

## 1. 生态三层

| 方案 | 定位 | 适用 |
| --- | --- | --- |
| Managed Deep Agents | 电池齐全（上下文压缩、虚拟文件系统、子 Agent） | 不想管基础设施 |
| Deep Agents SDK | 同样的 harness，自己托管 | 想要最大灵活 |
| LangChain `create_agent` | 高度可定制的最小 harness | 细粒度控制 |

## 2. 三者的关系

```
Managed Deep Agents（托管）
        ↑ 构建于
Deep Agents SDK（自托管）
        ↑ 构建于
LangChain agents（create_agent）
```

`create_deep_agent` 是 `create_agent` 的**预装配版本**，内置了文件系统、摘要、子 Agent、提示词缓存等能力。

## 3. 什么时候用 Deep Agents

| 需求 | 选择 |
| --- | --- |
| 最大能力 + 最少配置 | `create_deep_agent` |
| 细粒度控制 | `create_agent` + 自选 middleware |
| 不想管基础设施 | Managed Deep Agents |

## 4. Deep Agent 的额外能力

`create_deep_agent` 在 `create_agent` 之上自动装了：

- **文件系统工具**：`ls` / `glob` / `grep` / `read_file` / `write_file` / `edit_file` / `delete`
- **执行工具**：`execute`（跑 shell，需 sandbox backend）
- **子 Agent**：`task`（把复杂任务委派出去）
- **中间件栈**：`PatchToolCallsMiddleware`（修正工具调用）、`_ParentNotifierMiddleware`（子 Agent 回传）、摘要中间件

一句话：`create_agent` 是发动机，`create_deep_agent` 是配好方向盘、空调和后备箱的整车。
