import os
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
os.environ["HF_HUB_OFFLINE"] = "1"

from pathlib import Path

import numpy as np
import streamlit as st
from sentence_transformers import SentenceTransformer

import build_v2 as core

BASE = Path(__file__).resolve().parent


@st.cache_resource
def load_all():
    chunks = core.load_chunks()
    vecs = np.load(BASE / "output" / "embedding.npy")
    model = SentenceTransformer("BAAI/bge-small-zh-v1.5")
    return chunks, vecs, model


chunks, vecs, model = load_all()

st.title("DocPilot 文档问答")
question = st.text_input("你的问题")
top_k = st.slider("检索几块材料", 1, 5, 3)

if st.button("提问"):
    if not question.strip():
        st.warning("先把问题写进输入框。")
    else:
        kind = core.classifier.invoke(question).type
        st.caption(f"分类：{kind}")

        if kind == "chitchat":
            st.write("这是闲聊，我不去查文档。")
        elif kind == "out_of_scope":
            st.write("这个问题不在知识库范围内。")
        else:
            hits = core.retrieve(question, chunks, vecs, model, top_k)                                 # 空1：检索 → core.retrieve(question, chunks, vecs, model, top_k=top_k)
            if not hits:
                st.write("文档里没有找到相关内容。")
            else:
                answer = core.ask_llm(core.build_prompt(question, hits))                             # 空2：生成 → core.ask_llm(core.build_prompt(question, hits))
                st.subheader("回答")
                st.write(answer)
                st.subheader("来源")
                for score,c in hits:                         # 空3：拆包 → (score, c)
                    st.markdown(f"- {c['source']} p{c['page_start']}-{c['page_end']}（分数 {score:.4f}）")