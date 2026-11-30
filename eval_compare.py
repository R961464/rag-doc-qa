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
K = 3
C = 60          # RRF 常数


def load_jsonl(p):
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def main():
    chunks = load_jsonl(BASE / "output" / "chunks.jsonl")
    questions = load_jsonl(BASE / "eval" / "questions.jsonl")
    vecs = np.load(BASE / "output" / "embedding.npy")
    model = SentenceTransformer("BAAI/bge-small-zh-v1.5")

    bm25 = BM25Okapi([list(jieba.cut(c["text"])) for c in chunks])

    hit = {"vec": [0, 0], "bm": [0, 0], "rrf": [0, 0]}
    n = 0

    for item in questions:
        if item["source"] == "":
            continue
        n += 1

        qv = model.encode([item["q"]], normalize_embeddings=True)[0]
        vs = vecs @ qv
        bs = np.array(bm25.get_scores(list(jieba.cut(item["q"]))))

        order_v = np.argsort(-vs)
        order_b = np.argsort(-bs)

        rrf = np.zeros(len(chunks))
        for r, idx in enumerate(order_v):
            rrf[idx] += 1 / (C + r + 1)
        for r, idx in enumerate(order_b):
            rrf[idx] += 1 / (C + r + 1)
        order_r = np.argsort(-rrf)

        for name, order in (("vec", order_v), ("bm", order_b), ("rrf", order_r)):
            srcs = [chunks[i]["source"] for i in order[:K]]
            if srcs[0] == item["source"]:
                hit[name][0] += 1
            if item["source"] in srcs:
                hit[name][1] += 1

    print(f"正样本 {n} 条\n")
    print("方法       hit@1        hit@3")
    for name, label in (("vec", "纯向量"), ("bm", "纯BM25"), ("rrf", "RRF融合")):
        h1, h3 = hit[name]
        print(f"{label:<8} {h1}/{n} = {h1/n:.0%}   {h3}/{n} = {h3/n:.0%}")


if __name__ == "__main__":
    main()