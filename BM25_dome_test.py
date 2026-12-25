import os
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
os.environ["HF_HUB_OFFLINE"] = "1"

import json
from pathlib import Path

import jieba
import numpy as np
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer

BASE = Path(__file__).resolve().parent

chunks = []
for line in (BASE / "output" / "chunks.jsonl").read_text(encoding="utf-8").splitlines():
    if line.strip():
        chunks.append(json.loads(line))

docs = [list(jieba.cut(c["text"])) for c in chunks]
bm25 = BM25Okapi(docs)

q = "接口返回 401 是什么原因？"
bm = bm25.get_scores(list(jieba.cut(q)))

print("=== BM25 top3 ===")
for i in np.argsort(-bm)[:3]:
    print(f"  {bm[i]:.3f}  {chunks[i]['source']} p{chunks[i]['page_start']}")

vecs = np.load(BASE / "output" / "embedding.npy")
model = SentenceTransformer("BAAI/bge-small-zh-v1.5")
qv = model.encode([q], normalize_embeddings=True)[0]
vs = vecs @ qv

print("=== 向量 top3 ===")
for i in np.argsort(-vs)[:3]:
    print(f"  {vs[i]:.4f}  {chunks[i]['source']} p{chunks[i]['page_start']}")