"""执行 5 个待补输出的 notebook：允许报错以便一次性看全部问题。"""

import json
from pathlib import Path

import nbformat
from nbclient import NotebookClient

TARGETS = [
    Path(r"D:\uv-homework\lg\tutorial\07_summary.ipynb"),
    Path(r"D:\uv-homework\lg\tutorial\08_human_in_loop.ipynb"),
    Path(r"D:\uv-homework\lc\tutorials\scripts\ch09\07-rag-hybrid.ipynb"),
    Path(r"D:\uv-homework\lc\tutorials\scripts\ch09\08-rag-rerank.ipynb"),
    Path(r"D:\uv-homework\lc\tutorials\scripts\ch09\09-rag-eval.ipynb"),
]

for p in TARGETS:
    if not p.exists():
        print(f"缺失: {p}")
        continue
    nb = nbformat.read(str(p), as_version=4)
    try:
        NotebookClient(
            nb, timeout=900, kernel_name="python3", allow_errors=True,
            resources={"metadata": {"path": str(p.parent)}},
        ).execute()
        nbformat.write(nb, str(p))
        codes = [c for c in nb.cells if c.cell_type == "code"]
        errs = [o for c in nb.cells for o in c.get("outputs", []) if o.get("output_type") == "error"]
        print(f"\n{'='*60}\n{p.name}: cells={len(codes)} 有输出={sum(1 for c in codes if c.get('outputs'))} err={len(errs)}")
        for e in errs[:5]:
            print("  !!", e.get("ename"), "|", str(e.get("evalue"))[:180].replace("\n", " "))
    except Exception as exc:
        print(f"\n{p.name} 执行失败: {type(exc).__name__}: {str(exc)[:200]}")
