"""检查 uv sync 生成的环境是否可用（在 VS Code 里直接点 ▶ 运行）。"""

import importlib
import sys


def main() -> None:
    print("=" * 56)
    print("lc 环境自检（uv 管理）")
    print("=" * 56)
    print(f"Python 版本 : {sys.version.split()[0]}")
    print(f"解释器路径 : {sys.executable}")
    print("-" * 56)
    for name in [
        "langchain",
        "langchain_openai",
        "langchain_community",
        "langchain_text_splitters",
        "faiss",
        "dotenv",
        "rank_bm25",
        "deepagents",
        "ipykernel",
    ]:
        try:
            mod = importlib.import_module(name)
            ver = getattr(mod, "__version__", "?")
            print(f"{name:24} OK    {ver}")
        except Exception as exc:  # noqa: BLE001
            print(f"{name:24} FAIL  {type(exc).__name__}: {exc}")
    print("=" * 56)


if __name__ == "__main__":
    main()
