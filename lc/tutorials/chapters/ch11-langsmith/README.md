# Chapter 11 · LangSmith 观测

```python
import os
os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_API_KEY"] = "lsv2_..."
os.environ["LANGCHAIN_PROJECT"] = "langchainL"
```

跑完在 https://smith.langchain.com 能看到完整调用链：提示词、工具入参出参、token 消耗、耗时。

没有 Key 也能开发，只是看不到追踪面板。
