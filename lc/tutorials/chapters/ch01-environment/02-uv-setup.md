# 02 · 用 uv 管理项目

```powershell
uv --version                 # 0.13.8
uv sync                      # 按 uv.lock 还原 .venv
uv add 包名                  # 加依赖（写 pyproject.toml + uv.lock）
uv run 脚本.py               # 在项目环境里跑
uv tree                      # 看依赖树
```

要点：

- `.venv` 由 uv 创建，VS Code 里选 `Python 3.13.18 (lc)` 这个解释器
- 依赖声明在 `pyproject.toml`，精确版本在 `uv.lock`（要提交 git）
- 缓存与 Python 都放在 D 盘（`UV_CACHE_DIR` / `UV_PYTHON_INSTALL_DIR`）
