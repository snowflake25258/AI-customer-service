# 02 · create_deep_agent

> 配套脚本：`scripts/ch10/deep_agent.ipynb`

预装配完整中间件栈的 Agent。本节对比它与 `create_agent` 的区别。

## 1. 两种构建方式（同样的入参）

```python
agent = create_agent(model=llm, tools=[get_weather], system_prompt="你是助手。")
deck_agent = create_deep_agent(model=llm, tools=[get_weather], system_prompt="你是助手。")
```

参数几乎一样，区别藏在「装配」里：

- `create_agent` 是**裸 harness**，你传什么就只有什么
- `create_deep_agent` 的 tools 是**增量叠加**，还内置了文件系统、子 Agent 等一整套工具

## 2. 图结构对比（实测）

```
create_agent 节点 : ['__start__', 'model', 'tools', '__end__']
deep_agent 节点   : ['__start__', 'model', 'tools',
                     '_ParentNotifierMiddleware.after_agent',
                     'PatchToolCallsMiddleware.before_agent', '__end__']

deep_agent 额外节点: ['_ParentNotifierMiddleware.after_agent',
                      'PatchToolCallsMiddleware.before_agent']
```

两者都是 `CompiledStateGraph`，但 deep_agent 在 `before_agent` 和 `after_agent` 两处各多一个中间件节点。

## 3. 工具清单对比（实测）

```
deep_agent 内置 + 自定义工具数: 10
工具名: ['delete', 'edit_file', 'execute', 'get_weather',
         'glob', 'grep', 'ls', 'read_file', 'task', 'write_file']
```

你只传了 `get_weather`，另外 9 个是内置的。

## 4. 内置工具能力表

| 内置工具 | 能力 |
| --- | --- |
| `ls` / `glob` / `grep` | 浏览、检索文件 |
| `read_file` / `edit_file` | 读写文件 |
| `write_file` / `delete` | 写、删文件 |
| `execute` | 跑 shell 命令（需 sandbox backend） |
| `task` | 委派子 Agent |

## 5. 什么时候别用它

能力更强的代价是**不可控性上升**：

- 会读写文件、会跑命令 → 生产必须配 `interrupt_on` 做人工审批
- 内置工具会占 prompt 体积 → 小任务反而更慢更贵
- 调试链路更长 → 出问题不好定位

结论：**探索期用 deep agent，收敛期换回 `create_agent` + 精选 middleware**。
