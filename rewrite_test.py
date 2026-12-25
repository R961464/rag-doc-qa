import os
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
os.environ["HF_HUB_OFFLINE"] = "1"

import json
from pathlib import Path

import numpy as np
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from sentence_transformers import SentenceTransformer

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RAG = ROOT / "rag_demo"
load_dotenv(ROOT / ".env")

chunks = []
for line in (RAG / "output" / "chunks.jsonl").read_text(encoding="utf-8").splitlines():
    if line.strip():
        chunks.append(json.loads(line))

vecs = np.load(RAG / "output" / "embedding.npy")
embedder = SentenceTransformer("BAAI/bge-small-zh-v1.5")
llm = ChatOpenAI(model=os.getenv("LLM_MODEL"), api_key=os.getenv("LLM_API_KEY"),
                 base_url=os.getenv("LLM_BASE_URL"), temperature=0, timeout=60)


def top3(q):
    qv = embedder.encode([q], normalize_embeddings=True)[0]
    scores = vecs @ qv
    order = np.argsort(-scores)[:3]
    return [(round(float(scores[i]), 4), chunks[i]["source"]) for i in order]



qs = [
    "temperature 参数怎么设置才能让模型回答稳定",
    "温度设置 稳定性 一致性 可复现",
    "怎么让模型的回答更稳定、每次一样",
]

for q in qs:
    print(f"\n=== {q} ===")
    for s, src in top3(q):
        print(f"  {s}  {src}")