import os
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
os.environ["HF_HUB_OFFLINE"] = "1"

import json
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

BASE = Path(__file__).resolve().parent

rows = []
for line in (BASE / "output" / "chunks.jsonl").read_text(encoding="utf-8").splitlines():
    if line.strip():
        rows.append(json.loads(line))

vecs = np.load(BASE / "output" / "embedding.npy")
model = SentenceTransformer("BAAI/bge-small-zh-v1.5")

q = input("问题: ")
q_vec = model.encode([q], normalize_embeddings=True)[0]

scores = vecs @ q_vec         # 算出每个块和问题的分数
order = np.argsort(-scores)           # 分数从高到低，拿下标
top3 = order[:3]            # 取前 3 个下标

for i in top3:
    print(round(float(scores[i]), 4), rows[i]["source"],
          f"p{rows[i]['page_start']}-{rows[i]['page_end']}")