from pygments.styles import material  #语法高亮器

import chunk
import os
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"

from typing import Literal
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field       #根据一个画像步骤走
import json
from pathlib import Path

import numpy as np
import requests
from dotenv import load_dotenv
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


def retrieve(question, chunks, vecs, model, k=3):
    q_vec = model.encode([question], normalize_embeddings=True)[0]
    scores = vecs @ q_vec
    #vecs是转化文件的作用，将文件转化为二进制多从序列的方式
    order = np.argsort(-scores)
    hits = []
    #hits记录回答出来的问题，列表套字典
    for i in order[:k]:
        if scores[i] >= THRESHOLD:
            hits.append((float(scores[i]), chunks[i]))
    return hits


def build_prompt(question, hits):
    blocks = []
    for n, (score, chunk) in enumerate(hits, 1):
        blocks.append(f"【{n}】{chunk['source']} p{chunk['page_start']}-{chunk['page_end']}\n{chunk['text']}")
    material = "\n\n".join(blocks)
    return f"材料：\n{material}\n\n问题：{question}\n只依据上面的材料回答。回答不超过 80 字。"
"""
只发"为什么要用虚拟环境？"        → 它用通用知识答，可能对也可能编
发 材料 + 问题 + "只依据材料"     → 它只能照着材料答，没有就说没有
"""

class Intent(BaseModel):
    """判断问题属于哪一类。

    本知识库只覆盖 5 个主题：
    1. Python 环境配置  2. 大模型 API 规范  3. RAG 技术
    4. AI 应用开发岗位要求  5. 团队协作规范

    不属于以上任何主题，判为 out_of_scope。
    """
    type: Literal["doc_qa", "chitchat", "out_of_scope"] = Field(description="问题类型")


llm = ChatOpenAI(
    model=MODEL, api_key=API_KEY, base_url=BASE_URL, temperature=0, timeout=60,
)
classifier = llm.with_structured_output(Intent, method="function_calling")
def ask_llm(prompt):
    print("=== 发出去的 user 内容（前 200 字）===")
    print(prompt[:200])
    print("=====================================")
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

    question = input("问题: ")
    kind = classifier.invoke(question).type
    print("（分类：", kind, "）")

    if kind == "chitchat":
        print("这是闲聊，我不去查文档。有事问文档相关的问题就行。")
        return

    if kind == "out_of_scope":
        print("这个问题不在知识库范围内（Python 环境配置 / API 规范 / RAG / 岗位要求 / 团队协作）。")
        return
    hits = retrieve(question, chunks, vecs, model)

    if not hits:
        print("文档里没有")
        return

    prompt = build_prompt(question, hits)
    print("=== 送给模型的内容 ===")
    print(prompt[:300])
    print("====================")
    print(ask_llm(prompt))



if __name__ == "__main__":
    main()