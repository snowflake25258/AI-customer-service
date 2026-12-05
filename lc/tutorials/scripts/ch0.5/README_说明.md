# ch0.5 目录说明（老师课的 8 个演示）

全部用 **qwen3.8-flash**（与老师一致）+ 百炼 OpenAI 兼容接口，**每个 notebook 都已经跑过、带输出**，
打开就能看到结果；想重跑就点「全部运行」。

| 文件 | 中文名 | 讲什么 | 关键参数 |
| --- | --- | --- | --- |
| `1.basic_call_基础调用.ipynb` | 基础调用 | 最小可用的对话 + 返回结构（id/model/finish_reason/usage） | — |
| `2.Param_常用参数.ipynb` | 常用参数 | 同一句话在不同参数下的差别 | `temperature`、`max_tokens`、`extra_body.repetition_penalty`、`presence_penalty` |
| `3.prompt_提示词.ipynb` | 提示词 | 让模型只输出 JSON（三名学生信息）+ `json.loads` 解析；模板复用做分类 | 结构化输出、模板 `format` |
| `4.chain_of_thinking_思维链.ipynb` | 思维链 | 带历史对话的推理；要求「先 `<思考>` 再 `<答案>`」 | messages 多轮、system 约束 |
| `5.concluding_review_评论总结.ipynb` | 评论总结 | 两条商品评论 → Markdown 列表形式的优缺点 | 模板 + 循环 |
| `6.writing_结构化写作.ipynb` | 结构化写作 | 小红书测评笔记（Apple Watch S12），system 里写清 6 段结构 | 长 system prompt |
| `7.text_classify_文本分类.ipynb` | 文本分类 | 7 个客服问题 → 归入 7 个类别，并打印 `reasoning_content` | 分类模板 |
| `8.fewshot_少样本.ipynb` | 少样本 | 3 个示例教会情感判断，再对比零样本 vs 少样本 | few-shot 模板 |

## 怎么跑

1. 打开任意 notebook
2. 右上角「选择内核」→ `Python 3.13.18 (lc)`（就是 `.venv`）
3. 点「全部运行」

## 和老师版本的两处差别（都能用）

| 项 | 老师 | 这里 |
| --- | --- | --- |
| 接口地址 | 他自己的 `llm-xxx.cn-beijing.maas.aliyuncs.com` 专属地址 | `dashscope.aliyuncs.com/compatible-mode/v1` 公共地址 |
| 读取方式 | `os.getenv("DASHSCOPE_API_KEY")` | 同上，另外会用项目 `.env` 兜底 |

> 想换成自己空间的专属地址：把 `.env` 里 `DASHSCOPE_BASE_URL=` 改成控制台复制的那串即可。
