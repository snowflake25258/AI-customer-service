"""tutorial 04：FAISS 向量检索 —— 用本地玩具向量，离线可跑、不需要 Key。

运行：uv run tutorials/04_faiss_rag.py

说明：这里用「词袋哈希」造向量，只为演示 FAISS 的建库/检索链路；
      真实项目应换成 OpenAIEmbeddings / HuggingFaceEmbeddings 等语义向量模型，
      用法完全一样（把 BowEmbeddings 换掉即可）。
"""

import re

from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings

DOCS = [
    "uv 是 Rust 编写的 Python 包管理工具，可以替代 pip、virtualenv、pipx。",
    "uv sync 根据 pyproject.toml 和 uv.lock 同步虚拟环境。",
    "LangChain 用于编排大模型应用，核心概念有模型、提示词、链、记忆、检索。",
    "FAISS 支持高效的向量相似度检索，适合本地知识库问答。",
    "BM25 是基于词频的稀疏检索算法，对关键词命中很敏感。",
]


def tokenize(text: str) -> list[str]:
    """英文按单词、中文按二元组切，够玩具级检索用。"""
    low = text.lower()
    words = re.findall(r"[a-z0-9_.]+", low)
    han = re.findall(r"[\u4e00-\u9fff]", low)
    bigrams = ["".join(pair) for pair in zip(han, han[1:])]
    return words + bigrams


class BowEmbeddings(Embeddings):
    """词袋向量：维度 = 语料词表大小，计数后做归一化。"""

    def __init__(self, vocab: list[str]) -> None:
        self.vocab = {w: i for i, w in enumerate(vocab)}
        self.dim = len(self.vocab)

    def _vec(self, text: str) -> list[float]:
        vec = [0.0] * self.dim
        for tok in tokenize(text):
            idx = self.vocab.get(tok)
            if idx is not None:
                vec[idx] += 1.0
        norm = sum(v * v for v in vec) ** 0.5
        if norm:
            vec = [v / norm for v in vec]
        return vec

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._vec(t) for t in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._vec(text)


def main() -> None:
    print("=" * 60)
    print("tutorial 04 - FAISS 向量检索")
    print("=" * 60)

    vocab = sorted({tok for d in DOCS for tok in tokenize(d)})
    embeddings = BowEmbeddings(vocab)
    print(f"词表大小：{len(vocab)} 维")

    docs = [Document(page_content=d, metadata={"id": i}) for i, d in enumerate(DOCS)]
    store = FAISS.from_documents(docs, embeddings)
    print(f"已建立向量库，共 {len(docs)} 条文档")

    for query in ["uv 怎么同步环境", "向量检索库", "关键词检索算法"]:
        print("-" * 60)
        print(f"查询：{query}")
        results = store.similarity_search_with_score(query, k=2)
        for doc, score in results:
            print(f"  [{score:.3f}] {doc.page_content}")

    print("=" * 60)


if __name__ == "__main__":
    main()
