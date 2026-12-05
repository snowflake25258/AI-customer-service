"""
第一次对话 + 字段打印 + token 计费（命令行版，和 notebook 等价）。
前置：先运行 set_dashscope_key.ps1 配置 DASHSCOPE_API_KEY，再新开终端。
用法：uv run first_chat.py

功能说明：
1. 读取阿里云通义千问DashScope的API密钥（兼容OpenAI格式接口）
2. 发起一次简单对话请求
3. 打印接口返回的全部核心字段，方便看懂返回结构
4. 根据输入、输出token数量，自动计算本次调用费用
5. 捕获常见报错，给出错误提示
"""

# 导入系统环境变量模块，用来读取API密钥
import os

# dotenv：用来读取 .env 文件里的配置，把配置写到文件而不是硬编码写代码里
from dotenv import load_dotenv
# 导入openai包，DashScope提供兼容OpenAI的接口，所以直接用这个客户端
from openai import OpenAI

# -------------------------- 价格配置（通义qwen-plus定价，单位：元 / 百万tokens） --------------------------
IN_PRICE = 0.8   # 输入token单价：每100万输入token收费0.8元
OUT_PRICE = 2.7  # 输出token单价：每100万输出token收费2.7元


def main() -> int:
    """
    主函数：程序入口逻辑
    返回值int：0代表程序正常结束，非0代表出错（标准shell程序返回码）
    """
    # 加载当前目录下的 .env 文件，把里面的键值对加载到系统环境变量中
    load_dotenv()

    # 从环境变量读取 DashScope API Key，取不到就为空字符串，strip()去掉前后空格换行
    api_key = os.getenv("DASHSCOPE_API_KEY", "").strip()
    # 读取接口地址，如果.env没有配置，就使用DashScope默认兼容模式地址
    base_url = os.getenv("DASHSCOPE_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1")
    # 读取模型名称，优先读环境变量，为空则默认使用 qwen-plus
    model = os.getenv("DASHSCOPE_MODEL", "qwen-plus").strip() or "qwen-plus"

    # ====================== ① 打印当前读取到的配置信息 ======================
    print("=" * 62)
    print("① API Key 配置")
    print("=" * 62)
    print("环境变量名 : DASHSCOPE_API_KEY")
    # 密钥只展示前10位，后面打星号，防止密钥泄露
    print("API Key    :", (api_key[:10] + "*" * 9) if api_key else "(未设置)")
    print("接口地址   :", base_url)
    print("模型       :", model)

    # 判断密钥是否为空，没有密钥直接退出程序
    if not api_key:
        print("\n未读到 Key：先运行 set_dashscope_key.ps1，然后重开终端。")
        return 1  # 返回1，代表异常退出

    # 实例化OpenAI客户端，填入dashscope的key和兼容接口地址
    client = OpenAI(api_key=api_key, base_url=base_url)

    try:
        # 发起chat completion对话请求
        completion = client.chat.completions.create(
            model=model,  # 指定要调用的大模型
            # messages 对话上下文列表，由多条消息组成
            messages=[
                # system角色：系统提示词，用来设定助手身份、回答规则
                {"role": "system", "content": "你是一个简洁的中文助手，回答不超过 60 字。"},
                # user角色：用户提问内容
                {"role": "user", "content": "你是谁？"},
            ],
            temperature=0.3,  # 温度参数：控制随机性，0=最确定，1以上很发散，0.3适合稳定回答
        )
    # 捕获所有异常，不直接崩溃，方便调试
    except Exception as exc:  # noqa: BLE001  # noqa 是忽略代码规范检查的标记
        print(f"\n调用失败：{type(exc).__name__}: {exc}")
        # 常见错误码说明
        print("401=Key 错/未生效；400=模型名不对；429=免费额度用尽或被限流")
        return 1

    # 拿到返回结果里第一条回答消息对象
    msg = completion.choices[0].message
    # usage 里面存放token统计数据（输入、输出、总token）
    usage = completion.usage

    # ====================== ② 打印模型返回的回答内容 ======================
    print()
    print("=" * 62)
    print("② 第一次对话")
    print("=" * 62)
    print(msg.content)

    # ====================== ③ 逐条打印接口返回原始字段，学习返回结构 ======================
    print()
    print("=" * 62)
    print("③ 返回字段逐一打印")
    print("=" * 62)
    print("id                       :", completion.id)          # 本次请求唯一id，可用于日志、排查问题
    print("object                   :", completion.object)    # 对象类型，固定为chat.completion
    print("created                  :", completion.created)   # 请求生成时间戳（Unix时间，秒）
    print("model                    :", completion.model)     # 实际后端使用的模型
    print("system_fingerprint       :", getattr(completion, "system_fingerprint", None)) # 模型指纹，标识后端版本
    print("-" * 62)
    print("choices[0].index         :", completion.choices[0].index) # 当前这条回答的序号，多候选时用
    print("choices[0].finish_reason :", completion.choices[0].finish_reason) # 停止原因：stop正常结束 / length超长截断
    print("message.role             :", msg.role)              # 这条消息是谁发的：assistant助手
    print("message.content          :", msg.content)           # 助手输出文本
    print("message.reasoning_content:", getattr(msg, "reasoning_content", None)) # 思考链内容（思考模型才有，普通qwen-plus没有）
    print("-" * 62)
    print("usage.prompt_tokens      :", usage.prompt_tokens)   # 输入token数：system+user所有内容
    print("usage.completion_tokens  :", usage.completion_tokens)# 输出token数：助手回答内容
    print("usage.total_tokens       :", usage.total_tokens)    # 总token = prompt + completion

    # ====================== ④ token计费计算 ======================
    print()
    print("=" * 62)
    print("④ token 计费（输入 0.8 元/M，输出 2.7 元/M）")
    print("=" * 62)
    # 取出输入、输出token数量
    pt, ct = usage.prompt_tokens, usage.completion_tokens
    # 费用 = token数量 / 100万 * 单价
    cost_in = pt / 1_000_000 * IN_PRICE
    cost_out = ct / 1_000_000 * OUT_PRICE
    total = cost_in + cost_out

    # 格式化输出，:>4 右对齐占4字符，.8f 保留8位小数
    print(f"输入 {pt:>4} tokens × {IN_PRICE} 元/M = {cost_in:.8f} 元")
    print(f"输出 {ct:>4} tokens × {OUT_PRICE} 元/M = {cost_out:.8f} 元")
    print("-" * 62)
    print(f"本次合计 = {total:.8f} 元  ≈ {total * 100:.6f} 分")
    # 如果本次花费大于0，估算1元大概可以跑多少次这个对话
    if total > 0:
        print(f"1 元 ≈ {(1 / total):,.0f} 次这样的对话")
    print("=" * 62)

    return 0  # 正常结束返回0


if __name__ == "__main__":
    # 脚本直接运行时，执行main函数，并且把返回值交给SystemExit，给终端正确退出码
    raise SystemExit(main())
