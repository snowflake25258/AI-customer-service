# 作业说明 · RAG 工具（官方父子文档 + 混合检索 + 召回率）

> 脚本：`02-rag-父子块混合检索.ipynb`　语料：`赛事资料_历年日程与简介.md`

## 1. 要求与实现对照

| 作业要求 | 实现方式 |
| --- | --- |
| 文档 > 2000 字、含多种信息 | 2894 字符 / 2142 汉字 / 11 章：简介、历年赛程表、场馆交通、报名要求、赛制、奖项、往年赛题、后勤住宿、FAQ、训练选拔、赛事改革 |
| **父子块切分** | 官方 `ParentDocumentRetriever`：`child_splitter(chunk_size=40, overlap=0)` 建索引；`parent_splitter(chunk_size=300)` 存全文；`add_documents(docs)` 注入；命中子块后按 `doc_id` 回 `docstore` 取父块 |
| **混合检索** | BM25（中文二元组，跑在子块上）+ 向量（`ParentDocumentRetriever`）→ RRF 融合父块 |
| **返回召回率** | 15 条 QA，对比「纯向量 / 纯 BM25 / 混合」的 Recall@1 / @3 / @5 |
| 工具化 | `@tool search_competition_docs(question)`，内部混检 + 回父块 |

## 2. 官方父子文档怎么工作

```python
child_vectorstore = InMemoryVectorStore(embedding=embeddings)
parent_docstore = InMemoryStore()

parent_retriever = ParentDocumentRetriever(
    vectorstore=child_vectorstore,
    docstore=parent_docstore,
    child_splitter=RecursiveCharacterTextSplitter(chunk_size=40, chunk_overlap=0),
    parent_splitter=RecursiveCharacterTextSplitter(chunk_size=300),
    search_kwargs={"k": 6},
)
parent_retriever.add_documents(docs)      # 必须用 add_documents，不是 from_documents
```

内部两步：

1. **入库**：`parent_splitter` 把原文切成父块存进 `docstore`；再对每个父块用 `child_splitter` 切成子块存进 `vectorstore`，子块 metadata 带 `doc_id` 指回父块
2. **检索**：先用向量召回子块 → 用子块的 `doc_id` 到 `docstore` 取父块全文 → 返回父块给模型

实测规模：**父块 16 个（docstore），子块 119 个（vectorstore）**。

检索示例（问「比赛时长多久，可以用哪些语言，一等奖奖金多少」）：

```
- [P5] 五、赛制与题目 | 长度 247 字
- [P1] 一、赛事简介 | 长度 243 字
- [P6] 六、奖项设置 | 长度 199 字
```

## 3. 混合检索：RRF 融合

`ParentDocumentRetriever` 只管向量一路，要混合就得自己补 BM25：

```python
# 从子块仓库取子块（注意：store 里存的是 dict，字段是 text/vector/metadata）
children = [
    Document(page_content=item.get("text"), metadata=item.get("metadata", {}))
    for item in child_vectorstore.store.values()
]

bm25 = BM25Retriever.from_documents(children, preprocess_func=zh_bigram)   # 中文二元组
bm25.k = 6
```

两路父块 → 按父块 `id` 做 RRF：

```python
score = Σ 1 / (60 + rank)
```

RRF 只用排名不用分数，能安全融合「余弦相似度」和「BM25 分」这两种量纲不同的打分。

## 4. 召回率结果（实测）

```
检索方式        Recall@1  Recall@3  Recall@5
------------------------------------------
纯向量             87%      100%      100%
纯 BM25          87%       87%      100%
混合 RRF          93%      100%      100%

测试集 15 条｜候选父块 12 个（随机命中率约 25%）
```

结论：

- **Recall@1：混合 93% > 单路 87%**，融合确实提升了首条命中率
- 纯 BM25 在 Recall@3 掉到 87%：关键词匹配遇到「怎么去赛场」这类同义改写会漏
- 纯向量在 Recall@1 也会漏掉含具体数字/专名的问法（如「2024 年冠军」）
- 两者互补，融合后 @1 最高；@3/@5 已饱和（语料还小，12 个父块）

## 5. 指标定义

```
Recall@k = (前 k 个结果中包含正确父块的问题数) / 问题总数(15)
```

正确父块 = 人工标注的「这个问题应该看哪一节」，例如「报名什么时候截止？」→ `四、报名与参赛要求`。

## 6. 运行方式

```bash
cd D:\uv-homework\lc
uv run jupyter lab tutorials/scripts/homework/02-rag-父子块混合检索.ipynb
```

依赖：`faiss-cpu`（本项目用 InMemoryVectorStore 可不用）、`rank_bm25`、`langchain-community`、`langchain-classic`、`langchain-text-splitters`。

## 7. 踩坑记录

| 坑 | 现象 | 解决 |
| --- | --- | --- |
| 百炼 embedding 批量上限 | `batch size is invalid, it should not be larger than 10` | `OpenAIEmbeddings(..., chunk_size=10)` |
| 子块取出来是 dict | `AttributeError: 'dict' object has no attribute 'metadata'` | `InMemoryVectorStore.store` 的值是 `{id, vector, text, metadata}`，要用 `text` 字段手动转 `Document` |
| 文档字数不够 | 首版 1686 汉字，不满足 >2000 | 补「训练与选拔」「赛事改革与展望」，加到 2142 汉字 |
| 父块排序错乱 | 问赛程却返回报名要求 | 单向量路径按子块命中数排序不够稳，改用两路 RRF 融合 |
| 误用 `from_documents` | `ParentDocumentRetriever` 没有这个方法 | 必须 `add_documents(docs)` |
