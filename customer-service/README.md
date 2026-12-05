# 智能客服 Agent（PDF 知识库 + 真实订单库 + 人工审批 HITL + 前端界面）

一个可运行的客服示范项目：知识库来自 **PDF 售后服务手册**，订单来自 **真实 SQLite 数据库**，
退款走 **Human-in-the-loop 人工审批**（人工在网页上填写审批意见后才会真正执行），
后端 FastAPI，前端单页 HTML。

## 一、目录结构

```
customer-service/
├─ app/
│  ├─ kb.py             # PDF → 切分 → 向量化 → search_kb 工具
│  ├─ db.py             # SQLite 订单库：query_order / list_customer_orders / process_refund
│  ├─ agent.py          # create_agent + HumanInTheLoopMiddleware + InMemorySaver
│  ├─ main.py           # FastAPI：/chat、/resume、/health、/（前端）
│  └─ static/index.html # 聊天界面 + HITL 审批卡片
├─ data/
│  ├─ 售后服务手册.pdf    # 6 章政策（退货/换货/保修/退款/物流/发票）
│  └─ orders.db         # customers + orders 两张表，5 条真实订单
├─ make_data.py         # 生成 PDF 与 SQLite（一次性）
└─ test_client.py       # 端到端测试：中断 → 通过/驳回 → 校验数据库
```

## 二、启动

```bash
cd D:\uv-homework\customer-service
D:\uv-homework\lc\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8123
```

打开 <http://127.0.0.1:8123> 即可对话。

> 8000 端口常被占用，这里用 **8123**；如被占用改 `--port`。

## 三、三条链路

### 1）知识库：PDF → 向量检索

`kb.py` 用 `PyPDFLoader` 读 `data/售后服务手册.pdf`，`RecursiveCharacterTextSplitter(160/30)` 切分，
`text-embedding-v3` 同款 `qwen3.7-text-embedding-flash`（1024 维）向量化，FAISS 检索 Top-3，
封装为工具 `search_kb(question)`。

> 注意 `check_embedding_ctx_length=False` + `chunk_size=10`：百炼 embedding 单次最多 10 条。

### 2）订单：真实 SQLite

`db.py` 直接查 `orders.db`：

| 工具 | 作用 |
| --- | --- |
| `query_order(order_id)` | JOIN customers，返回商品/金额/状态/物流单号 |
| `list_customer_orders(customer_id)` | 列出某客户全部订单 |
| `process_refund(order_id, amount, reason)` | **高风险**：校验金额、状态后 UPDATE 为已退款 |

### 3）HITL：人工审批才生效

```python
create_agent(
    model=llm,
    tools=[search_kb, query_order, list_customer_orders, process_refund],
    middleware=[HumanInTheLoopMiddleware(interrupt_on={"process_refund": True})],
    checkpointer=InMemorySaver(),
)
```

流程：

```
用户：我的订单 ORD2024002 还没收到，想退款 269 元
  ↓
Agent 调 process_refund → 触发中断，返回 __interrupt__
  ↓
前端弹出审批卡片（工具名 / 参数 / 意见输入框 / 通过·驳回）
  ↓  人工填写意见并点击
POST /resume  {decision: approve|reject, note: "人工输入的内容"}
  ↓
approve → 真正执行退款，DB 状态改为「已退款」
reject  → 不执行，模型依据手册解释驳回原因
```

**关键点**：`decisions[].message` 就是人工输入的内容，会回传给模型作为「审批意见」。

## 四、接口

| 方法 | 路径 | 入参 | 返回 |
| --- | --- | --- | --- |
| POST | `/chat` | `{message, thread_id?}` | `{type:"interrupt", interrupt:{actions:[{tool,args,description}]}}` 或 `{type:"message", content}` |
| POST | `/resume` | `{thread_id, decision:"approve"\|"reject", note}` | 同 `/chat` |
| GET | `/health` | — | `{ok:true}` |

## 五、实测结果

| 场景 | 结果 |
| --- | --- |
| 发起退款 | `/chat` 返回 `type=interrupt`，参数 `{order_id, amount, reason}` |
| 审批**通过** | 退款执行，`ORD2024001` / `ORD2024005` 状态变为「已退款」 |
| 审批**驳回** | 不执行，`ORD2024003` 保持「已签收」，模型引用手册第 1、2 章解释「超过 7 天且非质量问题」 |
| 重复退款 | 工具校验状态，返回「不能重复退款」 |

数据库当前状态：

```
ORD2024001  无线降噪耳机 Pro   899.0  已退款   ← 审批通过
ORD2024002  智能手环 5        269.0  已发货   ← 待审批（未执行）
ORD2024003  机械键盘 K8       459.0  已签收   ← 审批驳回
ORD2024004  显示器 27 寸 2K  1299.0  退款中   ← 原库初始状态
ORD2024005  充电宝 20000mAh   129.0  已退款   ← 审批通过
```

## 六、演示参数（截图用）

```
http://127.0.0.1:8123/?q=问题&note=预填审批意见&auto=approve
```

- `q`：打开页面自动发送这条消息
- `note`：预填审批意见
- `auto=approve|reject`：自动点击通过/驳回

## 七、截图

| 文件 | 内容 |
| --- | --- |
| `../screenshots/20-客服前端-HITL.png` | 审批卡片：工具、参数、意见输入框、通过/驳回按钮 |
| `../screenshots/21-客服前端-审批后.png` | 审批通过后的完整对话（含「人工审批：通过｜意见」记录） |

## 八、可改进

- `InMemorySaver` 换 `SqliteSaver`/`PostgresSaver`，重启后中断状态不丢
- 前端加登录，`thread_id` 绑定用户，避免会话串号
- `process_refund` 增加幂等键（订单号 + 请求号），防重复提交
- 审批记录写入审计表（谁、何时、什么意见）
