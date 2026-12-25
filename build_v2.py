import os
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
os.environ["HF_HUB_OFFLINE"] = "1"

import json
import sys
from pathlib import Path
from typing import Literal

import numpy as np
import requests
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field
from sentence_transformers import SentenceTransformer

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

API_KEY = os.getenv("LLM_API_KEY")
BASE_URL = os.getenv("LLM_BASE_URL")
MODEL = os.getenv("LLM_MODEL")
THRESHOLD = 0.45


def load_chunks():
    chunks = []
    text = Path("output/chunks.jsonl").read_text(encoding="utf-8")
    for line in text.splitlines():
        if not line.strip():
            continue
        chunks.append(json.loads(line))
    return chunks


def retrieve(question, chunks, vecs, model, top_k=None, k=3):
    q_vec = model.encode([question], normalize_embeddings=True)[0]
    scores = vecs @ q_vec
    order = np.argsort(-scores)

    if top_k:
        k = top_k

    hits = []
    for i in order[:k]:
        if scores[i] >= THRESHOLD:
            hits.append((float(scores[i]), chunks[i]))
    return hits


def build_prompt(question, hits):
    blocks = []
    for n, (score, chunk) in enumerate(hits, 1):
        blocks.append(
            f"【{n}】{chunk['source']} p{chunk['page_start']}-{chunk['page_end']}\n{chunk['text']}"
        )
    material = "\n\n".join(blocks)
    return f"材料：\n{material}\n\n问题：{question}\n只依据上面的材料回答。回答不超过 80 字。"


class Intent(BaseModel):
    """判断问题属于哪一类。

    本知识库只覆盖 5 个主题：
    1. Python 环境配置  2. 大模型 API 规范  3. RAG 技术
    4. AI 应用开发岗位要求  5. 团队协作规范

    不属于以上任何主题，判为 out_of_scope。
    """

    type: Literal["doc_qa", "chitchat", "out_of_scope"] = Field(description="问题类型")


llm = ChatOpenAI(
    model=MODEL, api_key=API_KEY, base_url=BASE_URL, temperature=0, timeout=60
)
classifier = llm.with_structured_output(Intent, method="function_calling")


def ask_llm(prompt):
    resp = requests.post(
        f"{BASE_URL}/chat/completions",
        headers={"Authorization": f"Bearer {API_KEY}"},
        json={
            "model": MODEL,
            "messages": [
                {"role": "system", "content": "只能依据材料回答；材料里没有就直接说文档里没有。"},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.2,
        },
        timeout=60,
    )
    return resp.json()["choices"][0]["message"]["content"]


def main():
    chunks = load_chunks()
    vecs = np.load("output/embedding.npy")
    model = SentenceTransformer("BAAI/bge-small-zh-v1.5")

    if len(sys.argv) > 1:
        question = sys.argv[1]
    else:
        question = input("问题: ")

    top_k = None
    if "--topk" in sys.argv:
        top_k = int(sys.argv[sys.argv.index("--topk") + 1])

    kind = classifier.invoke(question).type
    print(f"（分类：{kind}）")

    if kind == "chitchat":
        print("这是闲聊，我不去查文档。有事问文档相关的问题就行。")
        return

    if kind == "out_of_scope":
        print("这个问题不在知识库范围内（Python 环境配置 / API 规范 / RAG / 岗位要求 / 团队协作）。")
        return

    hits = retrieve(question, chunks, vecs, model, top_k)
    if not hits:
        print("文档里没有")
        return

    prompt = build_prompt(question, hits)
    print(ask_llm(prompt))

    print("\n来源：")
    for score, c in hits:
        print(f"- {c['source']} p{c['page_start']}-{c['page_end']}  (分数 {score:.4f})")


if __name__ == "__main__":
    main()