import os
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
os.environ["HF_HUB_OFFLINE"] = "1"

from pathlib import Path

import numpy as np
from fastapi import FastAPI
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer

import build_v2 as core

BASE = Path(__file__).resolve().parent

# ↓ 起服务时执行一次，之后所有请求共用
chunks = core.load_chunks()
vecs = np.load(BASE / "output" / "embedding.npy")
model = SentenceTransformer("BAAI/bge-small-zh-v1.5")

app = FastAPI()


class AskRequest(BaseModel):
    question: str
    top_k: int = 3


@app.get("/ping")
def ping():
    return {"ok": True}


@app.post("/ask")
def ask(req: AskRequest):
    hits = core.retrieve(req.question, chunks, vecs, model, top_k=req.top_k)
    if not hits:
        return {"answer": "文档里没有找到相关内容。", "sources": []}

    answer = core.ask_llm(core.build_prompt(req.question, hits))
    sources = [
        {
            "source": c["source"],
            "page_start": c["page_start"],
            "page_end": c["page_end"],
            "score": round(s, 4),
        }
        for s, c in hits
    ]
    return {"answer": answer, "sources": sources}