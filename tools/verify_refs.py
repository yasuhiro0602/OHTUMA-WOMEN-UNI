#!/usr/bin/env python3
# index.html が読み込む全ファイルの実在確認 (静的 src/href, sw プリキャッシュ, 動的生成パス)
import json, os, re, sys
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
idx = open(os.path.join(OUT,"index.html"), encoding="utf-8").read()
refs = set()
for m in re.finditer(r'(?:src|href)="([^"#]+)"', idx):
    u = m.group(1)
    if u.startswith(("http://","https://","data:","mailto:","#")): continue
    u=u.split("?")[0]
    if "'" in u or "+" in u or " " in u: continue
    refs.add(u)
# sw precache
sw = open(os.path.join(OUT,"sw.js"), encoding="utf-8").read()
for m in re.finditer(r'"\./([^"]+)"', sw): refs.add(m.group(1))
# dynamic
gen = json.load(open(os.path.join(OUT,"gen-report.json"), encoding="utf-8"))
for i in range(1, gen["rich_files"]+1): refs.add(f"courses-rich-{i}.js")
for f in ["courses-light.js","plan-meta.js","firebase-config.js","version.json","terms.html","privacy.html"]:
    refs.add(f)
missing = [r for r in sorted(refs) if not os.path.exists(os.path.join(OUT, r))]
print(f"refs={len(refs)} missing={missing}")
for r in sorted(refs): print(("OK  " if os.path.exists(os.path.join(OUT,r)) else "MISS"), r)
sys.exit(1 if missing else 0)
