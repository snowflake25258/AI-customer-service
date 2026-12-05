"""tutorial 02：提示词模板 + 链（LCEL）—— 用假模型，离线可跑。

运行：uv run tutorials/02_prompt_chain.py

换成真模型只改一处：
    from langchain_openai import ChatOpenAI
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)   # 需要 .env 里配 OPENAI_API_KEY
"""

from langchain_core.language_models.fake_chat_models import FakeListChatModel
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate


def main() -> None:
    print("=" * 60)
    print("tutorial 02 - Prompt + Chain")
    print("=" * 60)

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "你是一个{role}，回答不超过 30 个字。"),
            ("human", "{question}"),
        ]
    )

    # 假模型：按顺序返回预设答案，用来演示链路，不消耗 token
    llm = FakeListChatModel(
        responses=[
            "uv 是 Rust 写的 Python 包管理器，比 pip 快很多。",
            "先用 uv sync 还原环境，再 uv run 跑脚本。",
        ]
    )

    chain = prompt | llm | StrOutputParser()

    for q in ["uv 是什么？", "这个项目怎么运行？"]:
        answer = chain.invoke({"role": "Python 助手", "question": q})
        print(f"问：{q}")
        print(f"答：{answer}")
        print("-" * 60)

    # 看看提示词被渲染成什么样
    print("渲染后的消息：")
    msgs = prompt.format_messages(role="Python 助手", question="uv 是什么？")
    for m in msgs:
        print(f"  [{m.type}] {m.content}")
    print("=" * 60)


if __name__ == "__main__":
    main()
