"""知识库：从 PDF 构建向量检索器，并封装成工具。"""

from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain.tools import tool

BASE_DIR = Path(__file__).resolve().parent.parent
PDF_PATH = BASE_DIR / "data" / "售后服务手册.pdf"

_splitter = RecursiveCharacterTextSplitter(chunk_size=160, chunk_overlap=30)
_retriever = None


def build_retriever():
    """加载 PDF → 切分 → 向量化 → 返回检索器（进程内缓存）。"""
    global _retriever
    if _retriever is not None:
        return _retriever

    docs = PyPDFLoader(str(PDF_PATH)).load()
    chunks = _splitter.split_documents(docs)

    embeddings = OpenAIEmbeddings(
        model="qwen3.7-text-embedding-flash",
        api_key=__import__("os").getenv("DASHSCOPE_API_KEY"),
        base_url=__import__("os").getenv("DASHSCOPE_BASE_URL"),
        check_embedding_ctx_length=False,
        chunk_size=10,
    )
    vs = FAISS.from_documents(chunks, embeddings)
    _retriever = vs.as_retriever(search_kwargs={"k": 3})
    return _retriever


@tool
def search_kb(question: str) -> str:
    """查询售后服务手册（退货、换货、保修、退款、物流、发票等政策）。

    Args:
        question: 用户的问题，例如 七天无理由退货有什么条件
    """
    docs = build_retriever().invoke(question)
    if not docs:
        return "知识库中没有找到相关规定"
    return "\n\n".join(f"- {d.page_content.strip()}" for d in docs)
