"""环境自检：依赖、密钥、数据、端口。运行：python scripts/check_env.py"""

import importlib
import os
import socket
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OK, BAD = "✅", "❌"

# 先加载 lc/.env，否则 os.getenv 读不到
try:
    from dotenv import load_dotenv

    for candidate in (ROOT / "lc" / ".env", ROOT / "customer-service" / ".env"):
        if candidate.exists():
            load_dotenv(candidate, override=True)
except Exception:
    pass


def check_module(name, label=None):
    try:
        mod = importlib.import_module(name)
        ver = getattr(mod, "__version__", "?")
        print(f"{OK} {label or name:26} {ver}")
        return True
    except Exception:
        print(f"{BAD} {label or name:26} 未安装")
        return False


def main():
    print("=" * 56)
    print("1) Python 与依赖")
    print("=" * 56)
    print(f"Python {sys.version.split()[0]}  ({sys.executable})")
    mods = ["langchain", "langchain_core", "langchain_openai", "langgraph",
            "deepagents", "fastapi", "uvicorn", "faiss", "fitz" if False else "pypdf"]
    for m in mods:
        check_module(m)

    print("\n" + "=" * 56)
    print("2) 密钥")
    print("=" * 56)
    env_file = ROOT / "lc" / ".env"
    print(f"{OK if env_file.exists() else BAD} lc/.env {'存在' if env_file.exists() else '缺失（复制 .env.example）'}")
    for k in ["DASHSCOPE_API_KEY", "DASHSCOPE_MODEL", "DASHSCOPE_BASE_URL"]:
        v = os.getenv(k, "")
        print(f"{OK if v else BAD} {k:22} {'已设置' if v else '未设置'}")

    print("\n" + "=" * 56)
    print("3) 数据")
    print("=" * 56)
    db = ROOT / "customer-service" / "data" / "orders.db"
    pdf = ROOT / "customer-service" / "data" / "售后服务手册.pdf"
    print(f"{OK if pdf.exists() else BAD} 售后服务手册.pdf")
    if db.exists():
        with sqlite3.connect(db) as c:
            n = c.execute("select count(*) from orders").fetchone()[0]
        print(f"{OK} orders.db（{n} 条订单）")
    else:
        print(f"{BAD} orders.db 缺失（运行 customer-service/make_data.py）")

    print("\n" + "=" * 56)
    print("4) 端口")
    print("=" * 56)
    for port in (8123, 5433):
        s = socket.socket()
        try:
            s.bind(("127.0.0.1", port))
            print(f"{OK} {port} 空闲")
        except OSError:
            print(f"{BAD} {port} 被占用")
        finally:
            s.close()

    print("\n完成。若全部 ✅，即可启动服务。")


if __name__ == "__main__":
    main()