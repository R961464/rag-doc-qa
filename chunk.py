import json
from pathlib import Path
import pares
COUNK_SIZE=300


#拿到每条一信息
def load_records():
    records = []
    #将它们读出来，从文件进入，里面是字符串
    text=Path("output/parsed.jsonl").read_text(encoding="utf-8")
    for line in text.splitlines():
        #拿到一条条信息，将他们左右两边的空去除
        line=line.strip()
        if not line:
            continue
        #json.loads将字符串转python对象
        #进入line里面，line里面存放着字符串，但是它本身是list
        #但内容是字符串使用用loads
        records.append(json.loads(line))
    return records
#chunks数据块,merge合并
#这个定义函数我看不懂merge_chunks
def merge_chunks(records,size=COUNK_SIZE):
    chunks=[]
    buf=""#当前这个袋子已经攒的文字
    page_start=None#从第几个袋子开始
    page_end=None#最后撞进来的是第几行
    cur_source=None#现在装的是哪个文件

    for r in records:
        #不懂下面那一条的代码
        #**不是同一个内存对象**
        if cur_source is not None and r["source"]!=cur_source:
            if buf.strip():
                chunks.append({"source":cur_source,"page_start":page_start,
                               "page_end":page_end,"text":buf.strip()})
            buf=""
            page_start=None

        cur_source=r["source"]
        if page_start is None:
            page_start=r["page"]
        page_end=r["page"]

        buf +=r["text"]+"\n"

        if len(buf)>=size:
            chunks.append({"source": cur_source, "page_start": page_start,
                           "page_end": page_end, "text": buf.strip()})
            buf=""
            page_start=None

    if buf.strip():
        chunks.append({"source": cur_source, "page_start": page_start,
                       "page_end": page_end, "text": buf.strip()})

    return chunks
#把打包好的块储存到json文件
def save_chunks(chunks, path="output/chunks.jsonl"):
    with open(path, "w", encoding="utf-8") as f:
        for chunk in chunks:
            f.write(json.dumps(chunk, ensure_ascii=False)+ "\n")

if __name__ == "__main__":
    records = load_records()
    chunks = merge_chunks(records)
    lens = [len(c["text"]) for c in chunks]
    print("records:", len(records))
    print("chunks:", len(chunks))
    print("min/max/avg:", min(lens), max(lens), round(sum(lens) / len(lens), 1))

    save_chunks(chunks)
    print("jsonl 行数:", len(Path("output/chunks.jsonl").read_text(encoding="utf-8").splitlines()))
    origin = sum(len(r["text"]) for r in records)
    total = sum(len(c["text"]) for c in chunks)
    print("原文", origin, "落袋", total, "差", total - origin, "应等于", len(records) - len(chunks))