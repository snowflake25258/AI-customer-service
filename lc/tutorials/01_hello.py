"""tutorial 01：确认环境可用 —— 不需要联网，也不需要 API Key。

运行：uv run tutorials/01_hello.py
"""

import sys
from importlib.metadata import PackageNotFoundError, version

PACKAGES = [
    "langchain",
    "langchain-core",
    "langchain-openai",
    "langchain-community",
    "langchain-text-splitters",
    "faiss-cpu",
    "python-dotenv",
    "rank-bm25",
    "deepagents",
    "ipykernel",
]


def main() -> None:
    print("=" * 60)
    print("tutorial 01 - 环境自检")
    print("=" * 60)
    print(f"Python 版本 : {sys.version.split()[0]}")
    print(f"解释器路径 : {sys.executable}")

    print("-" * 60)
    for name in PACKAGES:
        try:
            print(f"{name:26} {version(name)}")
        except PackageNotFoundError:
            print(f"{name:26} 未安装")

    print("-" * 60)
    import langchain  # noqa: F401
    import langchain_community  # noqa: F401
    import langchain_core  # noqa: F401
    import faiss  # noqa: F401

    print("import 检查   : langchain / langchain_core / langchain_community / faiss 全部 OK")
    print("=" * 60)


if __name__ == "__main__":
    main()
