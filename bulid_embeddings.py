import os
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"

import json
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

BASE = Path(__file__).resolve().parent

rows = []
for line in (BASE / "output" / "chunks.jsonl").read_text(encoding="utf-8").splitlines():
    if line.strip():
        rows.append(json.loads(line))

texts = [r["text"] for r in rows]

model = SentenceTransformer("BAAI/bge-small-zh-v1.5")
vecs = model.encode(texts,normalize_embeddings=True)                      # 把 texts 编码成向量，要归一化

np.save(BASE/"output"/"embedding.npy", vecs)               # 存到 output/embedding.npy
print("chunks:", len(rows), "shape:",vecs.shape)