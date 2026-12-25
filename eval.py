import os
os.environ["HF_HUB_OFFLINE"] = "1"
import json
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

BASE = Path(__file__).resolve().parent
K = 3


def load_jsonl(path):
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def main():
    chunks = load_jsonl(BASE / "output" / "chunks.jsonl")
    questions = load_jsonl(BASE / "eval" / "questions.jsonl")
    print(type(questions))
    vecs = np.load(BASE / "output" / "embedding.npy")
    model = SentenceTransformer("BAAI/bge-small-zh-v1.5")

    hit1 = 0
    hit3 = 0
    pos = []
    neg = []
    miss = []

    for item in questions:
        q_vec = model.encode([item["q"]], normalize_embeddings=True)[0]
        scores = vecs @ q_vec
        order = np.argsort(-scores)[:K]
        top_src = [chunks[i]["source"] for i in order]
        top1 = float(scores[order[0]])
        margin = float(scores[order[0]] - scores[order[1]]) if K>=2 else 0.0

        record = {"q": item["q"], "top1": top1, "margin": margin}

        if item["source"] == "":
            neg.append(record)
            continue

        pos.append(record)
        if top_src[0] == item["source"]:
            hit1 += 1
        if item["source"] in top_src:
            hit3 += 1
        else:
            miss.append({"q": item["q"], "top1": top1, "got": top_src[0]})

    n = len(pos)
    print(f"hit@1 = {hit1}/{n} = {hit1 / n:.0%}")
    print(f"hit@3 = {hit3}/{n} = {hit3 / n:.0%}")

    low_pos = min(p["top1"] for p in pos)
    high_neg = max(p["top1"] for p in neg)
    print(f"\ntop1   正样本最低 {low_pos:.4f} | 负样本最高 {high_neg:.4f}")

    low_pos_m = min(p["margin"] for p in pos)
    high_neg_m = max(p["margin"] for p in neg)
    print(f"margin 正样本最低 {low_pos_m:.4f} | 负样本最高 {high_neg_m:.4f}")

    print("\n正样本 top1 最低 3 个:")
    for p in sorted(pos, key=lambda x: x["top1"])[:3]:
        print(f"  top1={p['top1']:.4f} margin={p['margin']:.4f}  {p['q']}")

    print("\n负样本 top1 最高 3 个:")
    for p in sorted(neg, key=lambda x: x["top1"], reverse=True)[:3]:
        print(f"  top1={p['top1']:.4f} margin={p['margin']:.4f}  {p['q']}")

    if miss:
        print("\n没命中的:")
        for m in miss:
            print(f"  {m['q']}  （召回到了 {m['got']}）")


if __name__ == "__main__":
    main()