records = [
    {"source": "A", "page": 1, "text": "aaa"},
    {"source": "A", "page": 2, "text": "bbb"},
    {"source": "A", "page": 3, "text": "ccc"},
    {"source": "B", "page": 1, "text": "ddd"},
]

size = 5#超过长度就另打包
chunks = []#记录文件，打包块
buf = ""#记录长度
page_start = None
page_end = None
cur_source = None

for i, r in enumerate(records, 1):
    print(f"--- 第 {i} 轮: source={r['source']} page={r['page']} ---")
    print(f"    进循环前: cur={cur_source} ps={page_start} buf={buf!r}")

    if cur_source is not None and r["source"] != cur_source:
        print("    >> 换文件，先收尾")
        if buf.strip():
            chunks.append({"source": cur_source, "page_start": page_start, "page_end": page_end, "text": buf.strip()})
            print(f"    >> 出口①封袋: {chunks[-1]}")
        buf = ""
        page_start = None

    cur_source = r["source"]
    if page_start is None:
        page_start = r["page"]
    page_end = r["page"]

    buf += r["text"] + "\n"
    print(f"    装完: ps={page_start} pe={page_end} buf={buf!r} len={len(buf)}")

    if len(buf) >= size:
        chunks.append({"source": cur_source, "page_start": page_start, "page_end": page_end, "text": buf.strip()})
        print(f"    >> 出口②封袋: {chunks[-1]}")
        buf = ""
        page_start = None

if buf.strip():
    chunks.append({"source": cur_source, "page_start": page_start, "page_end": page_end, "text": buf.strip()})
    print("--- 循环结束 ---")
    print(f"    >> 出口③封袋: {chunks[-1]}")

print("\n最终 chunks，共", len(chunks), "条:")
for c in chunks:
    print("  ", c)