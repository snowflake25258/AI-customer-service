# LangGraph + LangChain 进阶课（复刻）

跟随课程整理，复用 `../lc/.venv` 环境（Python 3.13.18 + LangGraph 1.x）。

## 目录

```
lg/
├─ chapters/
│  └─ 03-prompt-lcel/
│     ├─ 03-1-messages-prompt.ipynb   消息体系 + ChatPromptTemplate
│     └─ 03-2-lcel-chain.ipynb        LCEL：模板 | 模型 | 解析器
└─ tutorial/
   ├─ 00_quickstart.ipynb             LangGraph Hello World（五步套路）
   ├─ 01_state_and_reducer.ipynb      State / Reducer（追加 vs 覆盖）
   ├─ 02_conditional_edges.ipynb      条件边：路由函数 + path_map
   ├─ 03_react_agent.ipynb            手写 ReAct：llm_call / tool_node / 条件边
   ├─ 04_persistence.ipynb            checkpointer + thread_id 多轮记忆
   ├─ 05_streaming.ipynb              stream_mode 四种 + v2 格式
   ├─ 06_functional_api.ipynb         @task / @entrypoint + while
   ├─ 07_summary.ipynb                上下文压缩：裁剪 / 摘要 / Middleware
   ├─ 08_human_in_loop.ipynb          interrupt() + Command(resume)
   ├─ 09_subgraph.ipynb               子图：共享 schema / 独立 schema
   ├─ 10_store_memory.ipynb           Store 长期记忆（跨线程）
   └─ 11_time_travel.ipynb            get_state_history / update_state
```

## 03 课要点

| 课 | 要点 | 实测 |
| --- | --- | --- |
| 03-1 | 四类消息 + `ChatPromptTemplate.from_messages` | 模板 → `[SystemMessage, HumanMessage]`，`input_variables=['question','role']` |
| 03-2 | LCEL 管道 `template \| model \| StrOutputParser` | `chain` 类型 `RunnableSequence`，输出是 `str` |

## LangGraph 要点

| 文件 | 关键 API | 记忆点 |
| --- | --- | --- |
| 00_quickstart | `StateGraph(MessagesState)` → `add_node` → `add_edge(START/END)` → `compile` → `invoke` | 五步套路 |
| 01_state_and_reducer | `Annotated[list, add_messages]`；`operator.add` | 不加 reducer 后写覆盖；并行写同一字段 → `InvalidUpdateError` |
| 02_conditional_edges | `add_conditional_edges(src, router, path_map)` | 路由函数返回节点名或 `END` |
| 03_react_agent | `tool_node` 遍历全部 `tool_calls`；工具出口用条件边做拦截 | 条件边 ≠ 遍历工具，是在「回模型前」加关卡 |
| 04_persistence | `compile(checkpointer=...)` + `thread_id` | 同线程累积，换 ID 隔离；`get_state_history` 时间旅行 |
| 05_streaming | `stream_mode` = values/updates/messages/custom；`version="v2"` | chunk 是 `{type,data}`；Jupyter 用 `await`，别 `asyncio.run` |
| 06_functional_api | `@task` 并发、`@entrypoint(checkpointer=...)` | checkpointer 绑装饰器，不是 `compile` |
| 07_summary | 裁剪 / 摘要 / `SummarizationMiddleware(trigger, keep)` | 摘要要保留「订单号、事实、未解决问题」 |
| 08_human_in_loop | `interrupt(payload)` + `Command(resume=...)` | 必须有 checkpointer，且同一 `thread_id` |
| 09_subgraph | 共享 schema 直接 `add_node(subgraph)`；独立 schema 节点内 `invoke` | 父图带 checkpointer，子图中断才生效 |
| 10_store_memory | `runtime.store.put/get/search`，namespace 元组分层 | Store 跨线程，Checkpointer 不跨 |
| 11_time_travel | `get_state` / `get_state_history` / `update_state` | 只改状态，不撤销副作用 |

## 运行

```powershell
cd D:\uv-homework\lc
.\.venv\Scripts\python.exe -m jupyter lab "D:\uv-homework\lg\tutorial\00_quickstart.ipynb"
```

> `07_summary` / `08_human_in_loop` 含模型调用，需联网并配置 `lc/.env`；
> 其中 `07_summary` 的摘要步骤在离线时会自动降级为占位文本。
