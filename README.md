# DocPilot — 本地文档问答助手

基于 RAG 的本地文档问答系统：把 5 份技术文档做成可检索的知识库，回答可溯源到具体文件与页码，材料里没有的内容会明确拒答。提供 Streamlit 界面、FastAPI 接口与 Docker 部署。

## 效果

| 指标 | 数值 | 说明 |
|---|---|---|
| hit@1 | 21/22 = 95% | 第 1 名即命中的比例 |
| hit@3 | 22/22 = 100% | 前 3 名含正确文档的比例 |

评测集 22 条正样本 + 8 条负样本。**语料只有 5 份文档、25 个块，主题区分度高，提问贴近原文措辞，因此这些数字不能外推到真实场景。**（详见 `eval_report_v1.md`）

## 功能

- Streamlit 界面：输入问题、滑块调 top-k、展示分类 / 回答 / 来源
- FastAPI：`GET /ping`、`POST /ask`（`question` + `top_k`）
- 意图分类：`doc_qa` / `chitchat` / `out_of_scope`，后两类不检索直接拒
- Docker：镜像内置依赖与模型，一条 `docker run` 启动

## 架构

```
离线准备（文档变了才重跑）
  docs/*.md|docx
    → parse.py            解析为记录      output/parsed.jsonl（303 条）
    → chunk.py            合并短段切块    output/chunks.jsonl（25 块，CHUNK_SIZE=300）
    → build_embeddings.py 向量化         output/embedding.npy（25 × 512）

在线问答（每次提问）
  问题 → 意图分类 → 问题向量 → 与 25 块做点积 → 排序取 top-k → 过阈值 0.45
       → 拼 prompt（材料 + 问题 + 约束）→ DeepSeek → 回答 + 来源

入口：app.py（Streamlit） / api.py（FastAPI）
容器：Dockerfile 构建时装依赖并预下载模型；.dockerignore 排除 .venv / .env
```

## 技术栈

- Python 3.12
- `sentence-transformers` + `BAAI/bge-small-zh-v1.5`（512 维，本地 CPU 推理）
- DeepSeek `deepseek-chat`（OpenAI 兼容接口）
- LangChain 1.x（结构化输出、`@tool`、`create_agent`）、FAISS
- 检索：归一化点积（等价余弦）；另实现 BM25 + RRF 做对比

## 目录

```
parse.py              解析 md / docx（含表格）
chunk.py              合并短段切块，CHUNK_SIZE = 300
build_embeddings.py   生成向量，存 embedding.npy
build_v2.py           核心函数：load_chunks / retrieve / build_prompt / ask_llm / classifier
app.py                Streamlit 界面
api.py                FastAPI 接口
rag_bare.py           阶段 B 端到端基线
eval.py               评测脚本：hit@1 / hit@3 / 分数分布
eval_compare.py       纯向量 / 纯 BM25 / RRF 对比
eval_report_v1.md     评测报告（含修订记录）
Dockerfile            镜像构建
dockerignore          构建时排除 .venv / .env 等
requirements.txt      依赖清单
docs/                 示例文档
output/               解析与向量产物
```

## 运行

### 本地

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

`.env`（在上一级目录，不要提交到仓库）：

```
LLM_API_KEY=sk-xxx
LLM_BASE_URL=https://api.deepseek.com/v1
LLM_MODEL=deepseek-chat
```

依次运行：

```bash
python parse.py             # docs → parsed.jsonl
python chunk.py             # parsed → chunks.jsonl
python build_embeddings.py  # chunks → embedding.npy
streamlit run app.py        # 界面
uvicorn api:app --port 8000 # 接口（可选）
python eval.py              # 跑评测
```

### Docker

```bash
docker build -t docpilot:v1 .
docker run -d --name docpilot -p 8501:8501 --env-file ..\.env docpilot:v1
```

打开 `http://localhost:8501`。镜像里已包含依赖与模型；`.env` 不进镜像，运行时才传入。

## 演示

[DocPilot 2 分钟演示视频（Docker 现场演示，GitHub Release）](https://github.com/R961464/rag-doc-qa/releases/tag/v1.0)

## 已知局限

- 语料小（5 份文档 / 25 块），评测数字不能外推到真实场景
- 口语化提问与文档措辞差距大时召回率下降
- 绝对相似度分数无法用于拒答：正样本最低 0.4750 < 负样本最高 0.5980，两条线重叠
- 拒答依赖 prompt 约束（“材料里没有就直说”），没有可靠阈值
- 未做 rerank；混合检索在本语料上测不出差异

## 设计取舍

- **不用向量库**：25 个块，全量点积即可，装 FAISS 反而增加依赖和隐藏行为
- **手写切分而非框架 TextSplitter**：按记录边界合并，不会在句子中间切断
- **意图分类前置**：闲聊 / 超纲直接拒，既省一次检索也避免“有来源的假答案”
- **模型烘进镜像**：容器内没有宿主缓存，代码又开了 `HF_HUB_OFFLINE`，所以构建时下载