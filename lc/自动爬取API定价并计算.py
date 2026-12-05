"""
第一次对话 + 字段打印 + token计费【B方案：爬虫自动拉取DashScope定价 + 本地缓存 + 兜底字典】
功能说明：
1. 自动爬取通义DashScope官网定价文档页面，解析qwen系列模型的输入、输出单价
2. 价格数据本地json缓存，默认缓存有效期12小时，有效期内不会重复发起网页请求，防止被限流
3. 缓存过期、网页改版、网络异常导致爬虫失败时，自动切换内置兜底价格字典，程序不会崩溃中断
4. 读取同目录.env配置文件，使用DashScope兼容OpenAI接口调用大模型
5. 打印接口返回全部原始字段、token统计明细、自动计算本次调用费用
前置准备：
1. 安装依赖包：uv pip install requests beautifulsoup4 python-dotenv openai
2. 同目录新建.env文件，写入 DASHSCOPE_API_KEY、DASHSCOPE_MODEL（模型名可选）
运行命令：uv run first_chat_auto_price.py
⚠️ 重要提醒：阿里云帮助文档页面一旦改版，爬虫解析规则失效，会自动启用兜底价格
"""

# -------------------------- 导入需要的模块 --------------------------
# os：操作系统模块，用来读取环境变量
import os
# json：json序列化模块，用来保存、读取价格缓存文件
import json
# time：时间模块，获取时间戳，用来判断缓存是否过期
import time
# Path：路径工具，跨平台处理文件路径（Windows/Linux都能用）
from pathlib import Path
# dotenv：读取.env配置文件，把配置加载到环境变量
from dotenv import load_dotenv
# openai客户端库，DashScope提供兼容OpenAI的接口，直接复用这个客户端
from openai import OpenAI
# requests：http请求库，用来访问阿里云定价网页
import requests
# BeautifulSoup：网页解析库，用来提取html里表格中的价格文字
from bs4 import BeautifulSoup

# -------------------------- 全局配置常量区（统一管理） --------------------------
# DashScope官方定价文档网页地址，爬虫目标页面
PRICE_URL = "https://help.aliyun.com/zh/dashscope/developer-reference/tongyi-thousand-5-price"
# 缓存文件名称，程序运行后会在当前文件夹自动生成这个文件
CACHE_FILE = Path("dashscope_price_cache.json")
# 缓存有效期：单位秒，12小时 = 12*60分钟*60秒
CACHE_TTL = 12 * 60 * 60
# 兜底价格字典：爬虫挂了的时候，程序会用这一组价格，需要手动维护更新
FALLBACK_PRICE_MAP = {
    "qwen-plus": {"in": 0.8, "out": 2.7},   # qwen-plus：输入0.8元/百万token，输出2.7元/百万token
    "qwen-turbo": {"in": 0.4, "out": 1.2},
    "qwen-max": {"in": 2.0, "out": 6.0},
    "qwen3": {"in": 0.7, "out": 2.4},
}
# 兜底的兜底：如果当前模型在上面字典里也找不到，就用这个默认单价
DEFAULT_IN = 1.0
DEFAULT_OUT = 3.0


def load_price_cache() -> tuple[dict, float | None]:
    """
    函数作用：读取本地的价格缓存文件
    返回值：元组 (价格字典, 缓存创建时间戳)
    如果缓存文件不存在、损坏、读取出错，返回空字典 + None
    """
    # 判断缓存文件是否存在，不存在直接返回空
    if not CACHE_FILE.exists():
        return {}, None
    try:
        # 打开缓存文件，utf-8编码读取，防止中文乱码
        with open(CACHE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        # 从json里面取出价格表和缓存时间
        price_map = data.get("price_map", {})
        cache_time = data.get("cache_time")
        return price_map, cache_time
    # 捕获读取异常：文件损坏、格式不对、json解析失败
    except Exception:
        return {}, None


def save_price_cache(price_map: dict):
    """
    函数作用：把刚刚爬虫拿到的最新价格，写入本地缓存json文件
    参数 price_map：模型价格字典
    """
    # 组装要写入json的数据：价格表 + 当前时间戳
    save_data = {
        "price_map": price_map,
        "cache_time": time.time()
    }
    # w模式：覆盖写入；ensure_ascii=False 中文正常显示；indent=2 格式化json，方便人看
    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(save_data, f, ensure_ascii=False, indent=2)


def fetch_dashscope_price() -> dict:
    """
    函数作用：爬虫，访问阿里云定价网页，解析表格拿到模型价格
    返回值：{模型名字小写: {"in":输入单价, "out":输出单价}}
    失败的时候返回空字典，交给上层函数走兜底逻辑
    """
    # 初始化空字典，用来存放解析出来的价格
    price_result = {}
    # 请求头，伪装成浏览器访问，不然阿里云可能直接拦截爬虫
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    try:
        # get请求访问定价页面，超时10秒，10秒连不上直接抛异常
        resp = requests.get(PRICE_URL, headers=headers, timeout=10)
        # 如果返回码不是200（404/500等），直接抛出异常
        resp.raise_for_status()
        # 把返回的html文本交给BeautifulSoup解析
        soup = BeautifulSoup(resp.text, "html.parser")
        # 选中页面里所有<table>里面的<tr>表格行
        for tr in soup.select("table tr"):
            # 取出一行里面所有<td>单元格
            td_list = tr.find_all("td")
            # 一行单元格少于3个，说明不是我们要的价格行，跳过
            if len(td_list) < 3:
                continue
            # 提取单元格文字，strip()去掉前后空格、换行符
            model_name_raw = td_list[0].get_text(strip=True).lower()
            in_price_raw = td_list[1].get_text(strip=True)
            out_price_raw = td_list[2].get_text(strip=True)
            # 只保留qwen开头的模型，其他模型直接跳过
            if "qwen" not in model_name_raw:
                continue

            # 内部小函数：从字符串里提取数字，过滤掉文字、符号
            def extract_float(s: str) -> float | None:
                nums = []
                for c in s:
                    # 只保留数字和小数点
                    if c.isdigit() or c == ".":
                        nums.append(c)
                num_str = "".join(nums)
                # 能转成浮点数就返回，否则返回None
                return float(num_str) if num_str else None

            in_p = extract_float(in_price_raw)
            out_p = extract_float(out_price_raw)
            # 输入、输出价格都成功解析出来，才存入字典
            if in_p is not None and out_p is not None:
                price_result[model_name_raw] = {"in": in_p, "out": out_p}
        # 返回解析完成的价格字典
        return price_result
    # 捕获所有网络、解析异常，出错直接返回空字典
    except Exception:
        return {}


def get_model_price() -> dict:
    """
    函数作用：统一获取价格表的入口，控制缓存逻辑
    执行顺序：读缓存 → 判断缓存有没有过期 → 过期就爬虫拉新 → 爬虫失败就返回兜底字典
    """
    # 调用函数读取缓存
    cache_map, cache_ts = load_price_cache()
    # 获取当前时间戳（从1970-01-01到现在的秒数）
    now = time.time()
    # 判断：缓存存在 + 缓存没过期 + 缓存里面有数据 → 直接使用缓存
    if cache_ts is not None and (now - cache_ts) < CACHE_TTL and cache_map:
        print("📌 使用本地缓存价格表（未过期）")
        return cache_map
    # 缓存过期或者不存在，打印提示，开始爬虫拉取官网价格
    print("🔍 缓存过期，正在从DashScope官网拉取最新定价...")
    new_price_map = fetch_dashscope_price()
    # 如果爬虫拿到了价格，写入缓存并且返回新价格
    if new_price_map:
        print("✅ 官网价格拉取成功，写入缓存")
        save_price_cache(new_price_map)
        return new_price_map
    # 爬虫失败，切换兜底价格
    else:
        print("⚠️ 官网爬虫失败，切换到内置兜底价格表！")
        return FALLBACK_PRICE_MAP


def main() -> int:
    """
    主函数：程序核心逻辑
    返回int：0=正常结束，非0=异常退出，符合终端程序标准退出码
    """
    # 加载同目录下.env文件，把配置加载进环境变量
    load_dotenv()
    # 读取环境变量：API密钥，取不到就为空字符串，strip去除首尾空格
    api_key = os.getenv("DASHSCOPE_API_KEY", "").strip()
    # 读取兼容接口地址，没有配置就用DashScope默认地址
    base_url = os.getenv("DASHSCOPE_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1")
    # 读取模型名称，为空就默认qwen-plus
    model = os.getenv("DASHSCOPE_MODEL", "qwen-plus").strip() or "qwen-plus"

    # 调用函数拿到价格总表
    price_map = get_model_price()
    # 用当前模型名去价格表里匹配，找不到就使用默认兜底单价
    price_info = price_map.get(model.lower(), {"in": DEFAULT_IN, "out": DEFAULT_OUT})
    IN_PRICE = price_info["in"]
    OUT_PRICE = price_info["out"]

    # ====================== ① 打印配置信息 ======================
    print("=" * 62)
    print("① API Key 配置")
    print("=" * 62)
    print("环境变量名 : DASHSCOPE_API_KEY")
    # 密钥只展示前10位，后面打星号，防止密钥泄露
    print("API Key    :", (api_key[:10] + "*" * 9) if api_key else "(未设置)")
    print("接口地址   :", base_url)
    print("模型       :", model)
    print(f"✅ 匹配价格：输入 {IN_PRICE} 元/Mtoken，输出 {OUT_PRICE} 元/Mtoken")
    # 判断密钥为空，直接退出程序，返回错误码1
    if not api_key:
        print("\n未读到 Key：先配置.env，然后重开终端。")
        return 1

    # 实例化OpenAI客户端，填入dashscope的key和兼容接口地址
    client = OpenAI(api_key=api_key, base_url=base_url)

    try:
        # 发起对话请求
        completion = client.chat.completions.create(
            model=model,  # 指定调用的大模型
            messages=[
                # system系统提示词：设定助手角色、回答规则
                {"role": "system", "content": "你是一个简洁的中文助手，回答不超过 60 字。"},
                # user用户消息：用户提问内容
                {"role": "user", "content": "你是谁？"},
            ],
            temperature=0.3,  # 温度参数：控制随机性，0最稳定，越高越有创意
        )
    # 捕获所有请求异常，不直接崩溃，打印错误信息
    except Exception as exc:
        print(f"\n调用失败：{type(exc).__name__}: {exc}")
        print("401=Key错/未生效；400=模型名不对；429=免费额度用尽或限流")
        return 1

    # 取出返回结果里助手消息对象
    msg = completion.choices[0].message
    # usage存放token统计数据
    usage = completion.usage

    # ====================== ② 打印模型回答 ======================
    print()
    print("=" * 62)
    print("② 第一次对话")
    print("=" * 62)
    print(msg.content)

    # ====================== ③ 逐条打印接口原始返回字段（学习用） ======================
    print()
    print("=" * 62)
    print("③ 返回字段逐一打印")
    print("=" * 62)
    print("id                       :", completion.id)          # 本次请求唯一ID，用于日志排查
    print("object                   :", completion.object)    # 对象类型，固定chat.completion
    print("created                  :", completion.created)   # Unix时间戳，请求生成时间
    print("model                    :", completion.model)     # 后端实际使用的模型
    # getattr：防止这个字段不存在时报错，不存在就返回None
    print("system_fingerprint       :", getattr(completion, "system_fingerprint", None))
    print("-" * 62)
    print("choices[0].index         :", completion.choices[0].index) # 当前这条候选回答序号
    print("choices[0].finish_reason :", completion.choices[0].finish_reason) # 停止原因：stop正常结束 / length超长截断
    print("message.role             :", msg.role)              # 消息角色：assistant助手
    print("message.content          :", msg.content)           # 助手输出文本
    print("message.reasoning_content:", getattr(msg, "reasoning_content", None)) # 思考内容，只有思考类模型才有
    print("-" * 62)
    print("usage.prompt_tokens      :", usage.prompt_tokens)   # 输入token：system+user全部内容
    print("usage.completion_tokens  :", usage.completion_tokens)# 输出token：助手回答内容
    print("usage.total_tokens       :", usage.total_tokens)    # 总token = 输入 + 输出

    # ====================== ④ token计费计算与打印 ======================
    print()
    print("=" * 62)
    print(f"④ token 计费（输入 {IN_PRICE} 元/M，输出 {OUT_PRICE} 元/M）")
    print("=" * 62)
    # 简写变量：pt=prompt_tokens输入，ct=completion_tokens输出
    pt, ct = usage.prompt_tokens, usage.completion_tokens
    # 费用公式：token数量 ÷ 100万 × 每百万token单价
    cost_in = pt / 1_000_000 * IN_PRICE
    cost_out = ct / 1_000_000 * OUT_PRICE
    total = cost_in + cost_out
    # :>4 右对齐占4字符；.8f 保留8位小数
    print(f"输入 {pt:>4} tokens × {IN_PRICE} 元/M = {cost_in:.8f} 元")
    print(f"输出 {ct:>4} tokens × {OUT_PRICE} 元/M = {cost_out:.8f} 元")
    print("-" * 62)
    print(f"本次合计 = {total:.8f} 元  ≈ {total * 100:.6f} 分")
    # 如果本次花费大于0，估算1元大约可以跑多少次这个对话
    if total > 0:
        print(f"1 元 ≈ {(1 / total):,.0f} 次这样的对话")
    print("=" * 62)
    # 正常结束返回0
    return 0


# 程序入口：只有直接运行这个py文件的时候，才执行main函数
if __name__ == "__main__":
    # 把main返回值交给SystemExit，给终端正确的退出码
    raise SystemExit(main())
