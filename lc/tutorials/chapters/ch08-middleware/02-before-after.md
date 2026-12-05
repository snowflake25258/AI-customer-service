# 02 · 前置 / 后置钩子

## 1. 两种钩子

| 钩子 | 时机 | 典型用途 |
| --- | --- | --- |
| `@before_model` | 调模型前 | 注入提示、裁剪历史、按权限裁剪 |
| `@after_model` | 调模型后 | 审查输出、记日志、改写回复 |

## 2. before_model

```python
from langchain.agents.middleware import before_model

@before_model
def add_reminder(request, handler):
    print("当前消息数:", len(request.state.get("messages", [])))
    return handler(request)
```

## 3. after_model

```python
@after_model
def log_reply(request, handler):
    response = handler(request)
    print("回复长度:", len(str(response)))
    return response
```

注意：不同版本这两个装饰器可能没导出，导入失败就用 `wrap_model_call` 替代（见 03 节）。
