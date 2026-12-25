from pygments.styles import material

import chunk
import os
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"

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
THRESHOLD = 0.62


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
    return f"材料：\n{material}\n\n问题：{question}\n只依据上面的材料回答。"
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

    question = input("问题: ")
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