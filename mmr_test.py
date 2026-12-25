import os
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
os.environ["HF_HUB_OFFLINE"] = "1"

import json
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RAG = ROOT / "rag_demo"

chunks = []
for line in (RAG / "output" / "chunks.jsonl").read_text(encoding="utf-8").splitlines():
    if line.strip():
        chunks.append(json.loads(line))

vecs = np.load(RAG / "output" / "embedding.npy")
model = SentenceTransformer("BAAI/bge-small-zh-v1.5")


def mmr(qv, lam=0.5, k=3):
    """MMR 选块：先选最相关，再选"相关且不重复"的"""
    sims = vecs @ qv                                   # 每块和问题的相似度
    selected = [int(np.argmax(sims))]                  # 第 1 块：最相关的

    while len(selected) < k:
        best_score, best_i = -1e9, None
        for i in range(len(chunks)):
            if i in selected:
                continue
            redundancy = max(float(vecs[i] @ vecs[j]) for j in selected)   # 和已选块的最大相似
            score = lam * sims[i] - (1 - lam) * redundancy                 # 相关 - 重复惩罚
            if score > best_score:
                best_score, best_i = score, i
        selected.append(best_i)

    return selected, sims


q = "为什么要用虚拟环境？"
qv = model.encode([q], normalize_embeddings=True)[0]

print("=== 纯 top3 ===")
sims_all = vecs @ qv
for i in np.argsort(-sims_all)[:3]:
    print(f"  {sims_all[i]:.4f}  {chunks[i]['source']} p{chunks[i]['page_start']}-{chunks[i]['page_end']}")

print("\n=== MMR top3 (λ=0.5) ===")
picked, sims = mmr(qv, lam=0.5, k=3)
for i in picked:
    print(f"  {sims[i]:.4f}  {chunks[i]['source']} p{chunks[i]['page_start']}-{chunks[i]['page_end']}")