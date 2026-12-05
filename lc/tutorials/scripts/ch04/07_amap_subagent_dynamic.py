"""高德天气查询（进阶版）：ToolRuntime + 子 Agent + wrap_model_call 动态选工具。

架构：

    主 Agent
      ├─ 工具① research_city_code  ──调用──> 子 Agent ──调用──> get_adcode（ToolRuntime 取 Key）
      │        └─ 把 adcode 写进 State，并把子 Agent 的回答作为 ToolMessage 回传
      └─ 工具② get_weather(adcode) （ToolRuntime 取 Key）

    wrap_model_call 中间件：
      State 里没有 adcode → 只暴露 research_city_code
      State 里有了 adcode → 只暴露 get_weather

运行：uv run 07_amap_subagent_dynamic.py
"""

import json
import os
import re
from dataclasses import dataclass
from typing import Annotated, Callable

import requests
from dotenv import load_dotenv
from langchain.agents import AgentState, create_agent
from langchain.agents.middleware import ModelRequest, ModelResponse, wrap_model_call
from langchain.tools import InjectedToolCallId, ToolRuntime, tool
from langchain_core.messages import HumanMessage, ToolMessage
from langchain_openai import ChatOpenAI
from langgraph.types import Command

load_dotenv(override=True)


# ==================== 1. 运行时上下文 ====================
@dataclass
class AmapContext:
    """调用时注入的高德配置，模型看不到。"""
    api_key: str
    base_url: str = "https://restapi.amap.com"


# ==================== 2. 子 Agent 用的底层工具 ====================
@tool
def get_adcode(city: str, runtime: ToolRuntime[AmapContext]) -> str:
    """查询城市的行政区编码 adcode 与经纬度。

    Args:
        city: 中文城市名，例如 合肥市
    """
    ctx = runtime.context
    try:
        data = requests.get(
            f"{ctx.base_url}/v3/geocode/geo",
            params={"key": ctx.api_key, "address": city},
            timeout=10,
        ).json()
    except Exception as exc:  # noqa: BLE001
        return json.dumps({"error": f"{type(exc).__name__}: {exc}"}, ensure_ascii=False)

    if data.get("status") != "1" or not data.get("geocodes"):
        return json.dumps({"error": data.get("info"), "infocode": data.get("infocode")}, ensure_ascii=False)

    geo = data["geocodes"][0]
    return json.dumps(
        {
            "adcode": geo.get("adcode"),
            "province": geo.get("province"),
            "city": geo.get("city"),
            "location": geo.get("location"),
        },
        ensure_ascii=False,
    )


@tool
def get_weather(adcode: str, runtime: ToolRuntime[AmapContext]) -> str:
    """按 adcode 查询实时天气。

    Args:
        adcode: 行政区编码，例如 合肥是 340100
    """
    ctx = runtime.context
    try:
        data = requests.get(
            f"{ctx.base_url}/v3/weather/weatherInfo",
            params={"key": ctx.api_key, "city": adcode, "extensions": "base"},
            timeout=10,
        ).json()
    except Exception as exc:  # noqa: BLE001
        return json.dumps({"error": f"{type(exc).__name__}: {exc}"}, ensure_ascii=False)

    if data.get("status") != "1" or not data.get("lives"):
        return json.dumps({"error": data.get("info"), "infocode": data.get("infocode")}, ensure_ascii=False)

    live = data["lives"][0]
    return json.dumps(
        {
            "city": live.get("city"),
            "weather": live.get("weather"),
            "temperature": live.get("temperature"),
            "winddirection": live.get("winddirection"),
            "windpower": live.get("windpower"),
            "humidity": live.get("humidity"),
            "reporttime": live.get("reporttime"),
        },
        ensure_ascii=False,
    )


# ==================== 3. 子 Agent（专门查 adcode） ====================
model = ChatOpenAI(
    model=os.getenv("DASHSCOPE_MODEL", "qwen3.8-flash"),
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url=os.getenv("DASHSCOPE_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1"),
)

city_agent = create_agent(
    model=model,
    tools=[get_adcode],
    system_prompt="你是城市编码查询助手。调用 get_adcode 查 adcode，最终只输出工具返回的 JSON，不要解释。",
    context_schema=AmapContext,
)


# ==================== 4. 把子 Agent 包装成工具 ====================
class AmapState(AgentState):
    adcode: str = ""


@tool
def research_city_code(
    city: str,
    tool_call_id: Annotated[str, InjectedToolCallId],
    runtime: ToolRuntime[AmapContext],
) -> Command:
    """让子 Agent 去查询城市的 adcode（复杂子任务交给独立 Agent 完成）。

    Args:
        city: 中文城市名，例如 合肥市
    """
    print(f"  ↳ 转交子 Agent 查询：{city}")
    sub = city_agent.invoke(
        {"messages": [HumanMessage(f"查询 {city} 的 adcode")]},
        context=runtime.context,          # ← 把 Key / base_url 透传给子 Agent
    )
    answer = sub["messages"][-1].content
    print(f"  ↳ 子 Agent 回答：{answer}")

    m = re.search(r'"adcode"\s*:\s*"(\d+)"', answer)
    code = m.group(1) if m else ""

    return Command(
        update={
            "adcode": code,
            "messages": [ToolMessage(content=answer, tool_call_id=tool_call_id)],
        }
    )


# ==================== 5. 动态选工具 ====================
@wrap_model_call
def dynamic_tools(
    request: ModelRequest,
    handler: Callable[[ModelRequest], ModelResponse],
) -> ModelResponse:
    """没有 adcode 时只能查编码；有了 adcode 就只能查天气。"""
    has_code = bool(request.state.get("adcode"))
    allow = {"get_weather"} if has_code else {"research_city_code"}
    picked = [t for t in request.tools if t.name in allow]
    print(f"  [中间件] state.adcode={request.state.get('adcode')!r} → 可用工具 {[t.name for t in picked]}")
    return handler(request.override(tools=picked))


# ==================== 6. 主 Agent ====================
main_agent = create_agent(
    model=model,
    tools=[research_city_code, get_weather],
    middleware=[dynamic_tools],
    state_schema=AmapState,
    context_schema=AmapContext,
    system_prompt="你是天气助手。先拿到城市 adcode，再查天气。",
)


def main() -> None:
    api_key = os.getenv("AMAP_API_KEY", "").strip()
    if not api_key:
        print("未配置 AMAP_API_KEY")
        return

    print("=" * 68)
    print("工具 schema（模型看不到 api_key / base_url）")
    print("  research_city_code:", research_city_code.args)
    print("  get_weather       :", get_weather.args)
    print("=" * 68)

    question = "合肥今天天气怎么样？"
    print("用户：", question)
    print("=" * 68)

    result = main_agent.invoke(
        {"messages": [{"role": "user", "content": question}]},
        context=AmapContext(api_key=api_key),
    )

    print("=" * 68)
    for msg in result["messages"]:
        msg.pretty_print()

    print("=" * 68)
    print("State 里记住的 adcode:", result.get("adcode"))
    print("最终回答：", result["messages"][-1].content)


if __name__ == "__main__":
    main()
