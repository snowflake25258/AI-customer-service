# 06 · 进阶 RAG（一）查询改写：Multi-Query

> 脚本：`scripts/ch09/06-rag-multiquery.ipynb`

`MultiQueryRetriever` 把一个问题改写成多个问法，合并检索提升召回。

## 1. 解决什么问题

用户问「合肥在新能源和芯片上都有哪些布局？」，单一向量只在合成语义上找，容易偏向其中一半。
改写成 3 个视角分别检索再取并集，覆盖面明显变宽。

## 2. 中文改写提示词

默认 prompt 是英文，中文场景必须自定义：

```python
ZH_PROMPT = PromptTemplate(
    input_variables=["question"],
    template=(
        "你是检索助手。针对下面的问题，生成 3 个不同角度的中文问法，用于向量检索。\n"
        "每行一个，不要编号，不要解释，不要输出其他内容。\n\n"
        "原始问题: {question}"
    ),
)
```

## 3. 构建

```python
multi_retriever = MultiQueryRetriever.from_llm(
    retriever=base_retriever,
    llm=llm,
    prompt=ZH_PROMPT,
    include_original=True,     # 保留原问题，防止改写跑偏
)
```

打开日志能看到改写了哪些问法：

```python
logging.getLogger("langchain_classic.retrievers.multi_query").setLevel(logging.INFO)
```

## 4. 实测对比

```
== 基础检索（单问法）==
- 蔚来汽车：位于合肥，属新能源汽车行业，以换电网络著称。
- 阳光电源：位于合肥，属新能源行业，主营光伏逆变器与储能系统。

== Multi-Query 检索 ==
Generated queries: [
  '合肥在新能源产业方面有哪些重点方向和布局？',
  '合肥在芯片产业方面有哪些政策支持和投资布局？',
  '合肥在新能源和芯片领域有哪些重大项目、企业集聚和研发平台？'
]
- 阳光电源（新能源）
- 蔚来汽车（新能源汽车）
- 长鑫存储（半导体）   ← 单问法漏掉的，多问法补上了
```

## 5. 代价与取舍

| 项 | 影响 |
| --- | --- |
| 成本 | 每次检索多 1 次 LLM 调用（改写） |
| 延迟 | 多一次模型往返 + N 次向量检索 |
| 收益 | 召回覆盖更广，尤其复合问题 |

生产上常用「多问法 + RRF 融合」而不是简单并集，避免单路噪声放大。

## 6. 与其它进阶手段的关系

| 手段 | 解决 |
| --- | --- |
| Multi-Query | 问题措辞单一 → 召回不全 |
| 混合检索（BM25+向量） | 关键词/语义各有盲区 |
| Rerank | 召回够但排序不准 |
| HyDE | 问题与文档措辞差异大 |
