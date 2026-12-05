# 03 · RAG 工具

> 脚本：`scripts/ch09/03-rag-tool.ipynb`

把检索器包装成工具，交给 Agent 调用。

## 1. 构建检索器

```python
docs = ["中国科学技术大学：位于合肥，属高校，量子信息与人工智能研究实力强。", ...]
documents = [Document(page_content=t) for t in docs]

vectorstore = FAISS.from_documents(documents, embeddings)
retriever = vectorstore.as_retriever(search_kwargs={"k": 2})
```

## 2. 包装成工具

```python
@tool
def search_knowledge_base(question: str) -> str:
    """在知识库中检索与问题相关的文档。"""
    result = retriever.invoke(question)
    return "\n\n".join(d.page_content for d in result) if result else "未找到"
```

要点：工具**只暴露问题参数**，检索细节（top-k、向量库）全部藏起来。

## 3. 组装 Agent

```python
agent = create_agent(model=llm, tools=[search_knowledge_base])
result = agent.invoke({"messages": [{"role": "user", "content": "合肥有哪些高校？"}]})
```

实测回答：列出检索到的安徽大学、合肥工业大学。

## 4. 小结

| 要点 | 说明 |
| --- | --- |
| 工具粒度 | 一个「检索」工具即可，不要把每个文档做成工具 |
| 返回形式 | 拼成带来源的字符串，方便模型引用 |
| k 值 | 太小漏信息、太大噪声多，2~4 起步 |
