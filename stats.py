import chunk
import json
from pathlib import Path

rows = []
for line in Path("output/chunks.jsonl").read_text(encoding="utf-8").splitlines():
    if line.strip():
        rows.append(json.loads(line))

stats = {}                       # 结构：source -> [块数, 总字数]
for r in rows:
    src = r["source"]
    if src not in stats:
        stats[src] = [0, 0]      # 第一次见这个文件，先初始化
    stats[src][0] += 1           # 块数 +1
    stats[src][1] += len(r["text"])   # 字数累加（这个块的 text 有多长？）

result = sorted(stats.items(), key=lambda x: x[1][1], reverse=True)   # 按总字数从多到少

for src, (n, chars) in result[:3]:     # 遍历排序结果的前 3 个
    print(f"{src}  {n} 块  {chars} 字")