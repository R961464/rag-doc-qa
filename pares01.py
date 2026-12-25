"""第 1 题（4 行以内） 写出：读 docs 目录下 01.md 的前 3 行，打印出来。"""
import json
from pathlib import Path
from docx import Document

records=[]
text=Path("docs/01_Python环境配置手册.md").read_text(encoding="utf-8")
for line in text.splitlines():
    records.append(line)
print(records[0:3])