# tutorials 目录说明（与老师课程结构一致）

```
tutorials/
├── chapters/                 ← 讲义（Markdown，按章分目录）
│   ├── ch01-environment/     环境准备：兼容接口、uv、第一次调用、SDK 对比
│   ├── ch02-model/           模型与参数：parameters、messages、bind_tools
│   ├── ch03-create-agent/    Agent：心智模型、最小 Agent、模型实例、核心组件、State、记忆对比
│   ├── ch04-tools/           工具：定义、报错、return_direct、subagent、ToolRuntime
│   ├── ch05-structured-output/  结构化输出
│   ├── ch06-streaming/       流式输出
│   ├── ch07-memory/          记忆（checkpointer / store）
│   ├── ch08-middleware/      中间件
│   ├── ch09-rag/             检索增强
│   ├── ch10-deep-agents/     Deep Agents
│   └── ch11-langsmith/       可观测性
└── scripts/                  ← 可运行代码（Notebook / py，按章分目录）
    ├── ch0.5/                课前热身 8 个 demo（基础调用 → 少样本）
    ├── ch01/verify.ipynb
    ├── ch02/1.invoke.ipynb, 2.bin_tools.ipynb
    ├── ch03/minimal.ipynb, model_instance.ipynb, components.ipynb, state_invoke.ipynb
    ├── ch3.5-functioncall/1.functionaling_example.ipynb, 2.mutifunctioncalling.ipynb
    ├── ch04/define_tools.ipynb, errors.ipynb, return_direct.ipynb, subagent_as_tool.ipynb, toolruntime.ipynb
    ├── ch05/basic.ipynb, complex.ipynb
    ├── ch06/  ch07/  ch08/     （待补）
```

## 怎么找文件

| 老师说 | 你打开 |
| --- | --- |
| 「Chapter 1 第一次调用」 | `chapters/ch01-environment/03-first-call.md` |
| 「Chapter 2 绑定工具」 | `chapters/ch02-model/03-bind-tools.md` + `scripts/ch02/2.bin_tools.ipynb` |
| 「Chapter 3 最小 Agent」 | `chapters/ch03-create-agent/02-minimal-agent.md` + `scripts/ch03/minimal.ipynb` |
| 「Chapter 3 核心组件」 | `chapters/ch03-create-agent/04-components.md` + `scripts/ch03/components.ipynb` |
| 「Chapter 3 State」 | `chapters/ch03-create-agent/05-state-invoke.md` + `scripts/ch03/state_invoke.ipynb` |

## 命名规则

- 讲义：`序号-英文短名.md`（老师原名，如 `03-first-call.md`）
- 脚本：老师原名 + 中文后缀，例如 `1.basic_call_基础调用.ipynb`（编号与老师一致，中文方便辨认）
- notebook 内部第一个 Markdown 单元是中文标题，打开就知道讲什么

## 环境

所有 notebook 都用 `.venv`（Python 3.13.18），模型 `qwen3.8-flash`，Key 从 `.env` / 环境变量 `DASHSCOPE_API_KEY` 读取。
