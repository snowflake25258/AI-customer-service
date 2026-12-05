"""订单库：真实 SQLite，提供查询与退款两个工具。"""

import sqlite3
from pathlib import Path

from langchain.tools import tool

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "orders.db"


def _conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@tool
def query_order(order_id: str) -> str:
    """按订单号查询订单详情（商品、金额、状态、下单时间、物流单号）。

    Args:
        order_id: 订单号，例如 ORD2024001
    """
    with _conn() as conn:
        row = conn.execute(
            """SELECT o.order_id, o.product, o.amount, o.status, o.created_at,
                      o.tracking_no, c.name, c.level
               FROM orders o JOIN customers c ON o.customer_id = c.customer_id
               WHERE o.order_id = ?""",
            (order_id,),
        ).fetchone()

    if row is None:
        return f"未找到订单 {order_id}"

    return (
        f"订单 {row['order_id']}｜客户 {row['name']}({row['level']})｜"
        f"商品 {row['product']}｜金额 {row['amount']} 元｜状态 {row['status']}｜"
        f"下单时间 {row['created_at']}｜物流单号 {row['tracking_no'] or '暂无'}"
    )


@tool
def list_customer_orders(customer_id: str) -> str:
    """查询某个客户的全部订单。

    Args:
        customer_id: 客户编号，例如 C001
    """
    with _conn() as conn:
        rows = conn.execute(
            "SELECT order_id, product, amount, status FROM orders WHERE customer_id = ?",
            (customer_id,),
        ).fetchall()

    if not rows:
        return f"客户 {customer_id} 没有订单记录"
    return "\n".join(
        f"- {r['order_id']} {r['product']} {r['amount']} 元（{r['status']}）" for r in rows
    )


@tool
def process_refund(order_id: str, amount: float, reason: str) -> str:
    """执行退款（高风险操作，需要人工审批后才会真正执行）。

    Args:
        order_id: 订单号
        amount: 退款金额（元）
        reason: 退款原因
    """
    with _conn() as conn:
        row = conn.execute(
            "SELECT order_id, amount, status FROM orders WHERE order_id = ?", (order_id,)
        ).fetchone()
        if row is None:
            return f"退款失败：未找到订单 {order_id}"
        if row["status"] in ("已退款", "退款中"):
            return f"退款失败：订单 {order_id} 当前状态为 {row['status']}，不能重复退款"
        if amount > row["amount"]:
            return f"退款失败：退款金额 {amount} 超过订单金额 {row['amount']}"

        conn.execute(
            "UPDATE orders SET status = '已退款' WHERE order_id = ?", (order_id,)
        )
        conn.commit()

    return f"已为订单 {order_id} 退款 {amount} 元，原因：{reason}，1-3 个工作日原路退回"
