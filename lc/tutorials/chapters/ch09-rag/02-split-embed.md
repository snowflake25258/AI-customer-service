# 02 · 文档切分与向量化

> 配套脚本：`scripts/ch09/02-split-embed.ipynb`（依赖 `卢浮宫.pdf`，同目录）

Splitter + Embedding + FAISS。整条 RAG 流水线：

```
数据源 → 加载（Loader）→ 分割（Splitter）→ 嵌入（Embedding）→ 储存（VectorStore）→ 检索（Retriever）
```

| 环节 | 本课用的组件 |
| --- | --- |
| 加载 | `PyPDFLoader` 读 PDF；`WikipediaLoader` 抓维基 |
| 分割 | `RecursiveCharacterTextSplitter(chunk_size=100, chunk_overlap=20)` |
| 嵌入 | 百炼 `text-embedding-v3`（1024 维） |
| 储存/检索 | `FAISS.from_documents(...)` + `.as_retriever()` |

## 1. 依赖

```python
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader
```

pip 侧需要：`faiss-cpu`、`pypdf`、`langchain-community`、`langchain-text-splitters`、`wikipedia`。

## 2. 准备文档并切分

```python
docs1 = [
    "合肥是安徽省省会，是长三角城市群副中心城市。",
    "合肥拥有中国科学技术大学、合肥工业大学、安徽大学等高校。",
    "合肥的代表性企业有科大讯飞、蔚来汽车、长鑫存储等。",
]

loader = PyPDFLoader("./卢浮宫.pdf")
docs2 = loader.load()

splitter = RecursiveCharacterTextSplitter(chunk_size=100, chunk_overlap=20)
chunks1 = splitter.create_documents(docs1)      # 直接吃字符串
chunks2 = splitter.split_documents(docs2)       # 吃 Document，保留 metadata（页码）
```

- `create_documents(list[str])`：从纯文本建块
- `split_documents(list[Document])`：切分已有文档，**保留下游需要的 metadata**

实测（PDF 1 页 → 6 块）：

```
PDF 页数: 1
strings 切分: 3 块
PDF 切分: 6 块
- 卢浮宫（法语：Musée du Louvre，英语：/ˈluːv(rə)/），正式名称为罗浮博物馆，位于法国巴黎市中心 …
```

### chunk_overlap 的影响

| overlap | 效果 |
| --- | --- |
| 大（如 20） | 相邻块共享更长尾巴，句子不易被切断；块数变多、成本上升 |
| 小（如 5） | 块数少、更省；边界处容易丢上下文 |

实测（无换行长文本，`chunk_size=100`）：

```
overlap=20 →  8 块 | 第 2 块开头: '12 世纪末至 13 世纪初的王宫，现在是一所综'
overlap= 5 →  7 块 | 第 2 块开头: '13 世纪初的王宫，现在是一所综合博物馆，亦是世'
```

同样 100 字一块，overlap 20 比 5 多出一块，第二块的起点也往后挪了——这就是重叠带来的差异。

## 3. 向量化入库并检索

```python
embeddings = OpenAIEmbeddings(
    model="text-embedding-v3",
    api_key=API_KEY,
    base_url=BASE_URL,
    check_embedding_ctx_length=False,   # 百炼必须关掉，否则会把文本转 token 数组
)

vectorstore = FAISS.from_documents(chunks2, embeddings)
retriever = vectorstore.as_retriever()

for r in retriever.invoke("卢浮宫正式名字是什么"):
    print(r.page_content)
```

实测返回（Top-4）：

```
- 卢浮宫（法语：Musée du Louvre，英语：/ˈluːv(rə)/），正式名称为罗浮博物馆 … （最相关）
- 亦是世界上最大的艺术博物馆之一，以及参观人数最多的博物馆 …
- 卢浮宫于 1793 年 8 月 10 日正式对外开放 …
- 装饰艺术和拿破仑三世套房著称 …
```

> 注意 `check_embedding_ctx_length=False`：OpenAI 默认会把长文本切成 token 数组发给服务端，
> 而百炼的 embedding 接口只接受字符串数组，不关掉会报参数错误。

## 4. 其他数据源：WikipediaLoader

```python
from langchain_community.document_loaders import WikipediaLoader

docs = WikipediaLoader(query="GTA6", load_max_docs=3, lang="zh").load()
```

实测抓到 3 篇：`俠盜獵車手VI`、`异环`、`Lapsus$`。

`langchain_community.document_loaders` 里还有上百个 Loader（CSV / HTML / Notion / Slack / 数据库…），
导入路径统一，换数据源只改一行。

> 维基偶尔会返回非 JSON（网络拦截/限流），生产上要加重试或换 `WebBaseLoader`。

## 5. 小结

| 步骤 | 关键 API | 要点 |
| --- | --- | --- |
| 加载 | `PyPDFLoader(path).load()` | 每页一个 `Document`，metadata 带页码 |
| 切分 | `RecursiveCharacterTextSplitter` | 优先按段落/句子切，`chunk_size` 控大小 |
| 嵌入 | `OpenAIEmbeddings(model="text-embedding-v3")` | 百炼要 `check_embedding_ctx_length=False` |
| 入库 | `FAISS.from_documents(chunks, embeddings)` | 纯本地，无需服务 |
| 检索 | `vectorstore.as_retriever()` | 返回 Top-K `Document`，按相似度排序 |
