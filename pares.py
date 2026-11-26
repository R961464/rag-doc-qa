
from pathlib import Path
from docx import Document
import json
"""
① 建一个空列表
② 定义一个页码变量，从 0 开始
③ 读文件（encoding="utf-8"）
④ 切成行的列表
⑤ 遍历每一行：
     - strip 去两端空白
     - 如果是空行 → 跳过
     - 页码 +1
     - 往列表里追加一条记录 {source, page, text}
⑥ 返回列表
"""
def records_md(path):
    records = []
    page = 0
    text= path.read_text(encoding="utf-8")#str
    lines = text.splitlines()#list,最好用splitlines
    for line in lines:
        if not line:
            continue
        page += 1
        records.append({"source":path.name,"page": page, "text": line})
    return records


"""
① 建空列表 + 页码
② 打开 docx（Document(path)）
③ 遍历段落 → 非空就追加一条
④ 遍历表格 → 行 → 单元格 → 用 " | " 拼成一行 → 追加一条
⑤ 返回列表
"""

def records_docx(path):
    records = []
    page = 0
    doc=Document(path)
    for para in doc.paragraphs:
        text = para.text.strip()#这里有个疑问
        if not text:
            continue
        page += 1
        records.append({"source":path.name,"page": page, "text": text})
    for table in doc.tables:
        for row in table.rows:
            cells =[c.text.strip() for c in row.cells]#这里有个疑问
            line=" | ".join(cells)#把一个格子的文本分清楚，一段文字为一个隔间类如 asdf | zxcv
            if not line.strip(" | "):#如果是 | 这样的就是毫无意义的信息需要跳过不记录
                continue
            page += 1
            records.append({"source": path.name, "page": page, "text": line})
    return records
"""
① 建 all_records 空列表
② 遍历 Path("docs").iterdir()
③ 按 p.suffix 分派：.md → parse_md，.docx → parse_docx
④ 用 extend 汇总
⑤ 写 output/parsed.jsonl（一行一条）
⑥ 打印条数
"""
def main():
    path=Path("docs")
    all_records = []
    for path in Path(path).iterdir():
        if path.suffix == ".md":
            all_records.extend(records_md(path))
        elif path.suffix == ".docx":
            all_records.extend(records_docx(path))
    out=Path("output/parsed.jsonl")
    out.parent.mkdir(parents=True, exist_ok=True)#查找是否有这个文件，没有就创建，有就跳过，但是跳过的要写exist)ok要不然会报错
    with out.open("w", encoding="utf-8") as f:
        for r in all_records:
            f.write(json.dumps(r,ensure_ascii=False) + "\n")

    print("共",len(all_records),"条")
if __name__ == "__main__":
    main()
