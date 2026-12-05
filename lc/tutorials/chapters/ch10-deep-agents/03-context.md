# 03 · 上下文管理

> 配套脚本：`scripts/ch10/context.ipynb`

Deep Agents 的上下文管理三件套：**Summarization、Memory、Skills**。

## 1. 三种机制

| 机制 | 作用 |
| --- | --- |
| Summarization | 溢出前压缩历史 |
| Memory | 启动时加载持久化指令 |
| Skills | 按需加载领域知识 |

每次模型调用有固定上下文窗口，Agent 运行时窗口会被历史消息、工具结果填满。三种机制各自应对一种压力：

- **Summarization**：窗口快满时，把早期对话压成摘要
- **Memory**：Agent 启动时读入长期指令（用户偏好、项目规范）
- **Skills**：只在需要时加载某领域知识，避免常驻 prompt

## 2. 手动装配 Summarization

`create_deep_agent` 已自动装配这些中间件。手动写一遍，理解背后的机制：

```python
from deepagents.middleware import SummarizationMiddleware
from deepagents.backends import StateBackend

backend = StateBackend()

agent = create_agent(
    model=llm,
    tools=[web_search],
    middleware=[SummarizationMiddleware(model=llm, backend=backend)],
)
```

> 注意：`deepagents` 版的 `SummarizationMiddleware` **必须**传 `backend`，
> 和 `langchain.agents.middleware` 里的同名类签名不同。

## 3. 自己写一个 web_search 工具

现成工具的坑：

| 工具 | 问题 |
| --- | --- |
| `WikipediaQueryRun` | 只能查维基百科 |
| `DuckDuckGoSearchRun` / `TavilySearchResults` | 缺依赖或需要 API Key |

所以用 `requests` 直接请求必应搜索页，正则抽取标题 / 链接 / 摘要：

```python
@tool
def web_search(query: str, limit: int = 5) -> str:
    resp = requests.get("https://www.bing.com/search",
                        params={"q": query, "setlang": "zh-Hans"},
                        headers=headers, timeout=10)
    blocks = re.findall(r'<li class="b_algo".*?</li>', resp.text, re.S)
    ...
```

实测输出：

```
找到 3 条结果：

LangChain 教程 | 菜鸟教程
  https://www.runoob.com/langchain/langchain-tutorial.html
  LangChain 是一套用于构建 AI 智能体和大语言模型应用的开发框架 …

LangChain 中文教程 | LangChain 中文文档
  https://langchain-doc.cn/
  …
```

## 4. 运行结果

Agent 调完 `web_search` 后，会把结果整理成表格：

| # | 教程名称 | 链接 |
| --- | --- | --- |
| 1 | LangChain 教程 \| 菜鸟教程 | runoob.com |
| 2 | LangChain 中文教程 | langchain-doc.cn |
| 3 | LangChain 完整教程（CSDN） | blog.csdn.net |

## 5. 小结

| 机制 | 触发时机 | 代价 |
| --- | --- | --- |
| Summarization | 接近窗口上限 | 多一次模型调用，摘要可能丢细节 |
| Memory | 启动时 | 常驻 prompt，占 token |
| Skills | 按需 | 需要设计检索/路由逻辑 |

生产建议：**Summarization 必开**，Memory 按用户维度存，Skills 用于领域知识较多的场景。
