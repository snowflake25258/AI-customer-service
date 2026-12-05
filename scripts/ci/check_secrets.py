"""CI：扫描密钥泄露与大文件（本地与 GitHub Actions 共用）。

规则：
1. 仓库内不得存在 .env（.env.example / .sample / .template 除外）
2. 文件内容不得出现真实 sk- Key（xxxx 占位符除外）
3. 单文件不得超过 20MB

用法：python scripts/ci/check_secrets.py
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKIP_DIRS = {".venv", "__pycache__", ".git", "node_modules", ".ipynb_checkpoints"}
BINARY_EXT = {".png", ".jpg", ".jpeg", ".gif", ".pdf", ".db", ".sqlite", ".docx",
              ".xlsx", ".pptx", ".zip", ".ico", ".woff", ".woff2", ".ttf"}
ALLOW_ENV = {".env.example", ".env.sample", ".env.template"}

KEY_RE = re.compile(r"sk-[A-Za-z0-9._-]{24,}")
PLACEHOLDER_RE = re.compile(r"sk-(x{8,}|your|xxx|你的)", re.I)
MAX_BYTES = 20 * 1024 * 1024


def iter_files():
    """优先只扫描 git 跟踪的文件（本地未跟踪的 .env 不算泄露）。"""
    try:
        import subprocess

        out = subprocess.run(
            ["git", "ls-files", "-z"],
            cwd=ROOT, capture_output=True, check=True, timeout=60,
        ).stdout.decode("utf-8", errors="ignore")
        paths = [x for x in out.split("\0") if x]
        if paths:
            for rel in paths:
                p = ROOT / rel
                if p.is_file():
                    yield p
            return
    except Exception:
        pass

    for p in ROOT.rglob("*"):
        if not p.is_file():
            continue
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        yield p


def main() -> int:
    problems = []
    n_env = n_key = n_big = 0

    for p in sorted(iter_files()):
        rel = p.relative_to(ROOT)
        name = p.name

        # 1) .env 文件
        if name == ".env" or (name.startswith(".env.") and name not in ALLOW_ENV):
            problems.append(f"[.env] 不应提交密钥文件: {rel}")
            n_env += 1
            continue

        # 2) 大文件
        try:
            size = p.stat().st_size
        except OSError:
            continue
        if size > MAX_BYTES:
            problems.append(f"[大文件] {rel} 有 {size/1024/1024:.1f} MB（上限 20MB）")
            n_big += 1

        # 3) 文本里的 Key
        if p.suffix.lower() in BINARY_EXT:
            continue
        try:
            text = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for m in KEY_RE.finditer(text):
            if PLACEHOLDER_RE.match(m.group(0)):
                continue
            line = text[: m.start()].count("\n") + 1
            masked = m.group(0)[:10] + "********"
            problems.append(f"[Key] {rel}:{line} 疑似真实 Key: {masked}")
            n_key += 1
            break

    if problems:
        print(f"发现 {len(problems)} 个问题：")
        for x in problems:
            print("  ❌", x)
        print("\n处理建议：")
        print("  1) .env 只留本地，模板改名 .env.example")
        print("  2) 删除真实 Key，改用环境变量读取")
        print("  3) 大文件用 .gitignore 排除或 Git LFS")
        return 1

    print("✅ 未发现 .env / 真实 Key / 超大文件")
    return 0


if __name__ == "__main__":
    sys.exit(main())
