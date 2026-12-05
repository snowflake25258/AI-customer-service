# Chapter 9 · RAG（检索增强）

流程：切分 → 向量化 → 存储 → 检索 → 拼进提示词。

```python
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings

splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
chunks = splitter.split_text(text)
store = FAISS.from_texts(chunks, OpenAIEmbeddings(...))
docs = store.similarity_search("问题", k=3)
```

本项目已安装 `faiss-cpu`，`tutorials/04_faiss_rag.py` 里有可离线跑的玩具版。

## 讲义索引

- [02 · 文档切分与向量化](02-split-embed.md)
