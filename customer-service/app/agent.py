"""客服 Agent：知识库 + 订单库 + 人工审批（HITL）。"""

import os
from pathlib import Path

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import InMemorySaver

from .db import list_customer_orders, process_refund, query_order
from .kb import search_kb

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR.parent / "lc" / ".env", override=True)
load_dotenv(BASE_DIR / ".env", override=False)

MODEL = os.getenv("DASHSCOPE_MODEL", "qwen3.8-flash")

SYSTEM_PROMPT = """你是某数码品牌的客服助手，名叫「小讯」。

工作方式：
1. 涉及退换货、保修、运费、发票等政策问题，先调用 search_kb 查售后服务手册，依据手册回答。
2. 用户提供订单号时，调用 query_order 查询真实订单，不要凭记忆编造。
3. 用户要求退款时，调用 process_refund 提交退款申请（该操作会转人工审批）。
4. 回答用中文、简洁、口语化；查不到的信息就说不知道，不要编造。

注意：退款金额不得超过订单金额；已退款/退款中的订单不能重复退款。"""


def build_agent():
    llm = ChatOpenAI(
        model=MODEL,
        api_key=os.getenv("DASHSCOPE_API_KEY"),
        base_url=os.getenv("DASHSCOPE_BASE_URL"),
        temperature=0,
    )

    agent = create_agent(
        model=llm,
        tools=[search_kb, query_order, list_customer_orders, process_refund],
        system_prompt=SYSTEM_PROMPT,
        middleware=[
            # 退款必须人工审批：命中 process_refund 就中断，等人工决定
            HumanInTheLoopMiddleware(interrupt_on={"process_refund": True}),
        ],
        checkpointer=InMemorySaver(),
    )
    return agent


agent = build_agent()
