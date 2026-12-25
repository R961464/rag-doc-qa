"""
读 output/chunks.jsonl，跳过空行
按 source 分组，每个文件统计两项：
块数（有几块）
覆盖页数 = 每块的 page_end - page_start + 1 加起来
"""
import json
from pathlib import Path

rows=[]
for line in Path('./output/chunks.jsonl').read_text(encoding="utf-8").splitlines():
    if not line.strip():
        continue
    rows.append(json.loads(line))

stats={}
for chunk in rows:
    src=chunk["source"]
    if src not in stats:
        stats[src]=[0,0]
    stats[src][0]+=1
    stats[src][1]+=chunk["page_end"]-chunk["page_start"]+1

result=sorted(stats.items(),key=lambda kv:kv[1][1],reverse=True)[:3]

for src,(n,pages) in result:
    print(f"{src} | {n} | {pages}")
