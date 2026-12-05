"""给 ch09 三个 notebook 的导入单元加 warnings 过滤，并重跑去掉弃用警告。"""

import json
from pathlib import Path

import nbformat
from nbclient import NotebookClient

FILES = [
    Path(r"D:\uv-homework\lc\tutorials\scripts\ch09\07-rag-hybrid.ipynb"),
    Path(r"D:\uv-homework\lc\tutorials\scripts\ch09\08-rag-rerank.ipynb"),
    Path(r"D:\uv-homework\lc\tutorials\scripts\ch09\09-rag-eval.ipynb"),
]

GUARD = """import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)   # 屏蔽 langchain-community 弃用提示
"""

for p in FILES:
    d = json.loads(p.read_text(encoding="utf-8"))
    patched = False
    for c in d["cells"]:
        if c["cell_type"] != "code":
            continue
        src = "".join(c["source"])
        if "OpenAIEmbeddings" in src and "filterwarnings" not in src:
            c["source"] = (GUARD + src).splitlines(keepends=True)
            patched = True
            break
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    print(("已加 warnings 过滤: " if patched else "未找到导入单元: ") + p.name)

print("\n重新执行……")
for p in FILES:
    nb = nbformat.read(str(p), as_version=4)
    NotebookClient(nb, timeout=900, kernel_name="python3", allow_errors=True,
                   resources={"metadata": {"path": str(p.parent)}}).execute()
    nbformat.write(nb, str(p))
    errs = [o for c in nb.cells for o in c.get("outputs", []) if o.get("output_type") == "error"]
    warns = 0
    for c in nb.cells:
        for o in c.get("outputs", []):
            if o.get("output_type") == "stream":
                t = o.get("text", "")
                t = "".join(t) if isinstance(t, list) else t
                if "DeprecationWarning" in t:
                    warns += 1
    print(f"{p.name:26} err={len(errs)} 警告输出={warns}")
