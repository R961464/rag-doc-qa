# rag-doc-qa

基于 RAG 的本地文档问答系统：把 5 份技术文档做成可检索的知识库，回答问题时可溯源到具体文件与页码，文档里没有的内容会明确拒答。

## 效果

| 指标 | 数值 | 说明 |
|---|---|---|
| hit@1 | 21/22 = 95% | 第 1 名即命中的比例 |
| hit@3 | 22/22 = 100% | 前 3 名含正确文档的比例 |

评测集 22 条正样本 + 8 条负样本。**语料只有 5 份文档、25 个块，主题区分度高，提问也贴近原文措辞，
因此这个数字不能外推到真实场景。**（详细分析见 `eval_report_v1.md`）

## 架构

```
离线（文档变了才跑）
  docs/*.md|docx
    → pares.py            解析为记录      output/parsed.jsonl  （303 条）
    → chunk.py            合并短段切块    output/chunks.jsonl  （25 块，300 字）
    → build_embeddings.py 向量化         output/embedding.npy （25 × 512）

在线（每次提问）
  问题 → 向量 → 与 25 块算余弦 → 取 top-3 → 拼「材料 + 问题」→ DeepSeek 生成
```

## 技术栈

- Python 3.12
- `sentence-transformers` + `BAAI/bge-small-zh-v1.5`（512 维，本地 CPU 推理）
- DeepSeek `deepseek-chat`（OpenAI 兼容接口）
- LangChain 1.x（LCEL、`create_agent`、`@tool`）、FAISS
- 检索：归一化点积（等价余弦）；另实现 BM25 + RRF 混合检索做对比

## 目录

```
pares.py              解析 md / docx（含表格）
chunk.py              合并短段切块，CHUNK_SIZE = 300
build_embeddings.py   生成向量，存 embedding.npy
rag_bare.py           端到端：检索 + 拼 prompt + 调 API
eval/                 评测集（30 条）与评测说明
eval.py               评测脚本，输出 hit@1 / hit@3 与分数分布
eval_compare.py       纯向量 / 纯 BM25 / RRF 三路对比
eval_report_v1.md     评测报告（含修订记录）
docs/                 示例文档
output/               解析与向量产物
```

## 运行

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

在 `.env` 里配置（不要提交到仓库）：

```
LLM_API_KEY=sk-xxx
LLM_BASE_URL=https://api.deepseek.com/v1
LLM_MODEL=deepseek-chat
```

依次运行：

```bash
python pares.py             # docs → parsed.jsonl
python chunk.py             # parsed → chunks.jsonl
python build_embeddings.py  # chunks → embedding.npy
python rag_bare.py          # 提问
python eval.py              # 跑评测
```

> 注意顺序：修改上游后必须重跑下游（解析 → 切块 → 向量 → 评测），否则会出现"块 34 条、向量 19 行"的数据错位。

## 已知局限

- 语料小（5 份文档 / 25 块），评测数字不能外推到真实场景
- 口语化提问与文档措辞差距大时召回率下降（向量匹配的是措辞，不是纯粹的"意思"）
- 绝对相似度分数无法用于拒答：正样本最低 0.4750 < 负样本最高 0.5980，两条线重叠
- 拒答依赖 prompt 约束（"材料里没有就直说"），没有可靠阈值
- 未做 rerank；混合检索在本语料上测不出差异（因干扰项不足）

## 设计取舍

- **不用向量库**：25 个块，全量点积即可，装 FAISS 反而增加依赖和隐藏行为
- **手写切分而非框架 TextSplitter**：按记录边界合并，不会在句子中间切断；
  实测框架版需要 `overlap=80`、块数增至 34 才能追平手写版的 25 块
