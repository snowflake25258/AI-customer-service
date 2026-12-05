"""端到端测试：对话 → HITL 中断 → 人工审批（通过/驳回）→ 验证数据库。"""

import json
import sqlite3
import sys
from pathlib import Path

import requests

BASE = "http://127.0.0.1:8123"
DB = Path(r"D:\uv-homework\customer-service\data\orders.db")


def show(title, obj):
    print(f"\n=== {title} ===")
    print(json.dumps(obj, ensure_ascii=False, indent=2))


def order_status(order_id):
    with sqlite3.connect(DB) as conn:
        row = conn.execute("SELECT status FROM orders WHERE order_id=?", (order_id,)).fetchone()
    return row[0] if row else None


print("审批前 ORD2024001 状态:", order_status("ORD2024001"))

# 1) 发起退款 → 触发中断
r = requests.post(f"{BASE}/chat", json={"message": "我的订单 ORD2024001 商品有质量问题，想退款 899 元"}, timeout=180)
data = r.json()
show("1. /chat 返回", data)
thread_id = data["thread_id"]

if data["type"] == "interrupt":
    # 2) 人工通过（附审批意见）
    r2 = requests.post(
        f"{BASE}/resume",
        json={"thread_id": thread_id, "decision": "approve", "note": "核实订单 ORD2024001 确有质量问题，同意全额退款 899 元"},
        timeout=180,
    )
    show("2. /resume（approve）返回", r2.json())

print("\n审批后 ORD2024001 状态:", order_status("ORD2024001"))

# 3) 第二条：驳回路径
print("\n" + "-" * 60)
print("审批前 ORD2024003 状态:", order_status("ORD2024003"))
r3 = requests.post(f"{BASE}/chat", json={"message": "订单 ORD2024003 用着不喜欢，帮我退款 459 元"}, timeout=180)
d3 = r3.json()
show("3. /chat 返回（第二条）", d3)

if d3["type"] == "interrupt":
    r4 = requests.post(
        f"{BASE}/resume",
        json={"thread_id": d3["thread_id"], "decision": "reject", "note": "已签收超过 7 天且无质量问题，不符合退款条件，驳回"},
        timeout=180,
    )
    show("4. /resume（reject）返回", r4.json())

print("\n驳回后 ORD2024003 状态:", order_status("ORD2024003"))
