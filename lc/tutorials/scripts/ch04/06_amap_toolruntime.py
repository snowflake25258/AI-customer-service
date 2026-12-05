"""用 LangChain 的 @tool + ToolRuntime 重做高德地图查询工具。

要点：API Key 和 服务地址 不写死在工具里、也不出现在工具 schema 里（模型看不到），
而是在 invoke 时通过 context=AmapContext(...) 传进来，工具里用 runtime.context 取。

运行：uv run 06_amap_toolruntime.py
"""

import json
import os
from dataclasses import dataclass

import requests
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool
from langchain.tools import ToolRuntime
from langchain_openai import ChatOpenAI

load_dotenv(override=True)


# ---------------- 1. 运行时上下文：Key + 服务地址 ----------------
@dataclass
class AmapContext:
    """调用时传入的高德配置，模型看不到这两个字段。"""
    api_key: str
    base_url: str = "https://restapi.amap.com"


# ---------------- 2. 两个工具：只声明业务参数 ----------------
@tool
def get_location(city: str, runtime: ToolRuntime[AmapContext]) -> str:
    """根据城市名查询它的行政区编码 adcode、经纬度和所属省市。

    Args:
        city: 城市/地名，中文，例如 合肥市、北京市
    """
    ctx = runtime.context          # ← Key 和 base_url 从这里拿
    url = f"{ctx.base_url}/v3/geocode/geo"
    try:
        resp = requests.get(url, params={"key": ctx.api_key, "address": city}, timeout=10)
        data = resp.json()
    except Exception as exc:  # noqa: BLE001
        return json.dumps({"error": f"请求失败：{type(exc).__name__}", "detail": str(exc)}, ensure_ascii=False)

    if data.get("status") != "1" or not data.get("geocodes"):
        return json.dumps({"error": data.get("info"), "infocode": data.get("infocode")}, ensure_ascii=False)

    geo = data["geocodes"][0]
    return json.dumps(
        {
            "city": city,
            "adcode": geo.get("adcode"),
            "location": geo.get("location"),          # "经度,纬度"
            "province": geo.get("province"),
            "cityname": geo.get("city"),
            "formatted_address": geo.get("formatted_address"),
        },
        ensure_ascii=False,
    )


@tool
def get_weather(adcode: str, runtime: ToolRuntime[AmapContext]) -> str:
    """根据 adcode 查询该城市的实时天气（天气现象、温度、风向风力、湿度）。

    Args:
        adcode: 行政区编码，必须先用 get_location 拿到，例如 北京是 110000
    """
    ctx = runtime.context
    url = f"{ctx.base_url}/v3/weather/weatherInfo"
    try:
        resp = requests.get(url, params={"key": ctx.api_key, "city": adcode, "extensions": "base"}, timeout=10)
        data = resp.json()
    except Exception as exc:  # noqa: BLE001
        return json.dumps({"error": f"请求失败：{type(exc).__name__}", "detail": str(exc)}, ensure_ascii=False)

    if data.get("status") != "1" or not data.get("lives"):
        return json.dumps({"error": data.get("info"), "infocode": data.get("infocode")}, ensure_ascii=False)

    live = data["lives"][0]
    return json.dumps(
        {
            "province": live.get("province"),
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


def main() -> None:
    api_key = os.getenv("AMAP_API_KEY", "").strip()
    if not api_key:
        print("未配置 AMAP_API_KEY：先运行 set_dashscope_key.py 或写进 .env")
        return

    model = ChatOpenAI(
        model=os.getenv("DASHSCOPE_MODEL", "qwen3.8-flash"),
        api_key=os.getenv("DASHSCOPE_API_KEY"),
        base_url=os.getenv("DASHSCOPE_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1"),
    )

    print("=" * 66)
    print("工具 schema（注意：里面没有 api_key / base_url）")
    print("-" * 66)
    print("get_location 参数:", get_location.args)
    print("get_weather  参数:", get_weather.args)
    print("=" * 66)

    agent = create_agent(
        model=model,
        tools=[get_location, get_weather],
        system_prompt="你是地图助手。用户给城市名时，先用 get_location 拿 adcode，再用 get_weather 查天气。",
        context_schema=AmapContext,      # 声明上下文类型
    )

    prompt = "合肥今天天气怎么样？"
    print("用户：", prompt)
    print("-" * 66)

    result = agent.invoke(
        {"messages": [{"role": "user", "content": prompt}]},
        context=AmapContext(api_key=api_key),   # ← Key 与地址在这里注入
    )

    for msg in result["messages"]:
        msg.pretty_print()

    print("=" * 66)
    print("最终回答：", result["messages"][-1].content)


if __name__ == "__main__":
    main()
