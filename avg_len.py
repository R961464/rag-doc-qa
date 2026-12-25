"""
01_Python环境配置手册.md  5 块  平均 273 字
"""

from pathlib import Path
import json
row=[]
for line in Path('./output/chunks.jsonl').read_text(encoding="utf-8").splitlines():
    if line.strip():
        row.append(json.loads(line))
sroce={}
for chunk in row:
    src=chunk["source"]
    if src not in sroce:
        sroce[src]=[0,0]
    sroce[src][0]+=1
    sroce[src][1]+=len(chunk["text"])
result=sorted(sroce.items(), key=lambda x:x[1][1] / x[1][0], reverse=True)[:3]

for src,(i,chars) in result:
    print(f"{src},{i}kuai,平均数{chars // i}")