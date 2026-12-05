"""tutorial 03：文本切分 + BM25 关键词检索 —— 离线可跑。

运行：uv run tutorials/03_splitter_bm25.py
"""

from langchain_community.retrievers import BM25Retriever
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

TEXT = """uv 是 Astral 团队用 Rust 写的 Python 包管理工具，速度比 pip 快十倍以上。
uv 可以管理虚拟环境、依赖、Python 版本，还能运行一次性工具 uvx。
uv sync 会读取 pyproject.toml 和 uv.lock，把虚拟环境同步到一致状态。
uv.lock 锁定了所有依赖的精确版本，应该提交到版本控制。
LangChain 是一个构建大模型应用的框架，核心是模型、提示词、链和检索。
FAISS 是 Facebook 开源的向量检索库，适合本地做相似度搜索。
BM25 是经典的稀疏检索算法，擅长关键词匹配。
"""


def main() -> None:
    print("=" * 60)
    print("tutorial 03 - 文本切分 + BM25")
    print("=" * 60)

    # 1) 切分
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=60,
        chunk_overlap=10,
        separators=["\n", "。", "，", " "],
    )
    chunks = splitter.split_text(TEXT)
    print(f"原文 {len(TEXT)} 字，切成 {len(chunks)} 段：")
    for i, c in enumerate(chunks, 1):
        print(f"  [{i}] {c}")
    print("-" * 60)

    # 2) 建 BM25 索引
    docs = [Document(page_content=c, metadata={"chunk": i}) for i, c in enumerate(chunks, 1)]
    retriever = BM25Retriever.from_documents(docs)
    retriever.k = 2

    # 3) 检索
    for query in ["uv.lock 要不要提交", "向量检索用什么库"]:
        hits = retriever.invoke(query)
        print(f"查询：{query}")
        for h in hits:
            print(f"  -> {h.page_content}")
        print("-" * 60)

    print("=" * 60)


if __name__ == "__main__":
    main()
