"""CI：校验所有 .ipynb 的 JSON 结构与 nbformat 合法性（无第三方依赖）。

用法：python scripts/ci/check_notebooks.py
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKIP_DIRS = {".venv", "__pycache__", ".git", "node_modules", ".ipynb_checkpoints"}


def iter_notebooks():
    for p in ROOT.rglob("*.ipynb"):
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        yield p


def main() -> int:
    files = sorted(iter_notebooks())
    errors = []

    for p in files:
        rel = p.relative_to(ROOT)
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            errors.append(f"{rel}: JSON 解析失败 -> {e}")
            continue
        except UnicodeDecodeError as e:
            errors.append(f"{rel}: 编码不是 UTF-8 -> {e}")
            continue

        if data.get("nbformat") != 4:
            errors.append(f"{rel}: nbformat 不是 4（实际 {data.get('nbformat')}）")
        cells = data.get("cells")
        if not isinstance(cells, list) or not cells:
            errors.append(f"{rel}: 没有 cells")
            continue
        for i, c in enumerate(cells):
            if "cell_type" not in c or "source" not in c:
                errors.append(f"{rel}: 第 {i} 个 cell 缺 cell_type/source")
                break
            if c["cell_type"] not in ("code", "markdown", "raw"):
                errors.append(f"{rel}: 第 {i} 个 cell 类型异常 {c['cell_type']}")
                break

    print(f"检查 notebook: {len(files)} 个")
    if errors:
        print(f"\n发现 {len(errors)} 个问题：")
        for e in errors:
            print("  ❌", e)
        return 1
    print("✅ 全部 notebook 结构合法")
    return 0


if __name__ == "__main__":
    sys.exit(main())
