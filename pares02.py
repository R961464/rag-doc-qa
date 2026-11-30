#解析文件
from pathlib import Path
from docx import Document
import json
path = Path("docs")
def records_md(path):
    records = []
    page = 0
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    for line in lines:
        line = line.strip()
        if not line:
            continue
        page += 1
        records.append({"source": path.name, "page": page, "text": line})
    return records

def records_docx(path):
    records = []
    page = 0
    doc = Document(path)

    # 第一部分：段落
    for para in doc.paragraphs:
        text = para.text.strip()
        if not text:
            continue
        page += 1
        records.append({"source": path.name, "page": page, "text": text})

    # 第二部分：表格
    for table in doc.tables:
        for row in table.rows:
            cells = [c.text.strip() for c in row.cells]
            line = " | ".join(cells)                    # 用 " | " 把 cells 连成一个字符串
            if not line.strip(" | "):
                continue
            page += 1
            records.append({"source":path.name,"page":page,"text":line})           # 和上面一样的三个字段

    return records

def main():
    out=Path("output/parsed02.jsonl")
    all_records = []
    for p in Path("docs").iterdir():
        if p.suffix == ".md":
            all_records.extend(records_md(p))
        if p.suffix == ".docx":
            all_records.extend(records_docx(p))
    with open(out, "w",encoding="utf-8") as f:
        for r in all_records:
            f.write(json.dumps(r, ensure_ascii=False)+"\n")
    print("共", len(all_records), "条")

if __name__ == "__main__":
    main()