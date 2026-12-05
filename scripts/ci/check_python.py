"""CI：语法检查所有 .py（只解析不执行，不需要装依赖）。

用法：python scripts/ci/check_python.py
"""

import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKIP_DIRS = {".venv", "__pycache__", ".git", "node_modules", "build", "dist"}


def main() -> int:
    files = []
    for p in ROOT.rglob("*.py"):
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        files.append(p)

    errors = []
    for p in sorted(files):
        rel = p.relative_to(ROOT)
        try:
            src = p.read_text(encoding="utf-8")
        except UnicodeDecodeError as e:
            errors.append(f"{rel}: 编码不是 UTF-8 -> {e}")
            continue
        try:
            ast.parse(src, filename=str(rel))
        except SyntaxError as e:
            errors.append(f"{rel}:{e.lineno}: 语法错误 -> {e.msg}")

    print(f"检查 Python 文件: {len(files)} 个")
    if errors:
        print(f"\n发现 {len(errors)} 个问题：")
        for e in errors:
            print("  ❌", e)
        return 1
    print("✅ 全部 .py 语法正确")
    return 0


if __name__ == "__main__":
    sys.exit(main())
