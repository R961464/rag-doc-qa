import os
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"

import json
from pathlib import Path

import numpy as np#这个导入的包是专门计算二进制，序列，向量等
from sentence_transformers import SentenceTransformer


def load_chunks():
    chunks = []
    text = Path("output/chunks.jsonl").read_text(encoding="utf-8")
    for line in text.splitlines():
        if not line.strip():
            #避免空行出现，无意义数据
            continue
        chunks.append(json.loads(line))
    return chunks


def main():
    chunks = load_chunks()
    vecs = np.load("output/embedding.npy")
    #(19, 512) 全部块的向量  bge-small-zh 是 512 维
    #读取这个文件的向量或者是说二进制
    model = SentenceTransformer("BAAI/bge-small-zh-v1.5")#中文语句模型bge-small-zh-v1.5

    q = input("问题: ")
    q = "为这个句子生成表示以用于检索相关文章：" + q
    q_vec = model.encode([q], normalize_embeddings=True)[0]   # (512,) 问题的向量，文字转换为向量
    #【q】是批量转换为向量

    #normalize_embedding向量归一化，把所有长度锁死再一个值内

    scores = vecs @ q_vec          # 19 个分数
    order = np.argsort(-scores)    # 19 个下标，从高分到低分
    top5 = order[:5]               # 前 5 个

    for i in top5:
       if scores[i] >=0.45:
           temp = True
           print(round(float(scores[i]), 4),chunks[i]["source"])
           print(len(chunks[i]["text"]))

    if not temp:
        print("分数小于0.45，不给予打印")

if __name__ == "__main__":
    main()