"""FastAPI 后端：对话 + HITL 审批 + 静态前端。"""

import uuid
from pathlib import Path
from typing import Literal

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from langchain_core.messages import HumanMessage
from langgraph.types import Command
from pydantic import BaseModel

from .agent import agent

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(title="智能客服 Agent")


class ChatIn(BaseModel):
    message: str
    thread_id: str | None = None


class ResumeIn(BaseModel):
    thread_id: str
    decision: Literal["approve", "reject"]
    note: str = ""


def _extract_interrupt(result: dict):
    """把 LangGraph 的 interrupt 转成前端好展示的结构。"""
    interrupts = result.get("__interrupt__")
    if not interrupts:
        return None

    it = interrupts[0]
    value = getattr(it, "value", None) or {}
    requests = value.get("action_requests") if isinstance(value, dict) else None
    if not requests and isinstance(value, dict):
        requests = value.get("requests") or []

    items = []
    for r in requests or []:
        items.append(
            {
                "tool": r.get("name") or r.get("action") or "process_refund",
                "args": r.get("args") or r.get("arguments") or {},
                "description": "退款属于高风险操作，需人工核对订单与金额后执行",
            }
        )

    if not items:
        items = [{"tool": "process_refund", "args": {}, "description": "该操作需要人工审批"}]

    return {"id": getattr(it, "id", None), "actions": items, "raw": str(value)[:500]}


def _extract_reply(result: dict) -> str:
    messages = result.get("messages") or []
    if not messages:
        return "（没有回复）"
    last = messages[-1]
    content = getattr(last, "content", "") or ""
    if isinstance(content, list):
        content = "".join(
            b.get("text", "") if isinstance(b, dict) else str(b) for b in content
        )
    return str(content).strip() or "（没有回复）"


@app.post("/chat")
async def chat(body: ChatIn):
    thread_id = body.thread_id or uuid.uuid4().hex[:8]
    config = {"configurable": {"thread_id": thread_id}}

    result = agent.invoke(
        {"messages": [HumanMessage(content=body.message)]}, config=config
    )

    interrupt = _extract_interrupt(result)
    if interrupt:
        return {"thread_id": thread_id, "type": "interrupt", "interrupt": interrupt}
    return {"thread_id": thread_id, "type": "message", "content": _extract_reply(result)}


@app.post("/resume")
async def resume(body: ResumeIn):
    config = {"configurable": {"thread_id": body.thread_id}}

    # 真正的人工输入：decision + note 都来自前端用户
    resume_value = {
        "decisions": [
            {
                "type": body.decision,
                "message": body.note or ("同意退款" if body.decision == "approve" else "驳回退款申请"),
            }
        ]
    }

    result = agent.invoke(Command(resume=resume_value), config=config)

    interrupt = _extract_interrupt(result)
    if interrupt:
        return {"thread_id": body.thread_id, "type": "interrupt", "interrupt": interrupt}
    return {
        "thread_id": body.thread_id,
        "type": "message",
        "content": _extract_reply(result),
    }


@app.get("/health")
async def health():
    return {"ok": True}


@app.get("/")
async def index():
    return FileResponse(STATIC_DIR / "index.html")


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
