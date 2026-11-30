import re
from pathlib import Path

mapa_path = Path("puzzles/gsmg_5btc/MAPA_GSMG.html")
text = mapa_path.read_text(encoding="utf-8")

for tid in ["ceros", "balance"]:
    m = re.search(r'id=["\']' + tid + r'["\'][^>]*>(.*?)(?=<div class="band"|<div class="law"|<div class="row"|\Z)', text, re.DOTALL)
    if m:
        content = m.group(1)
        clean = re.sub(r'<[^>]+>', ' ', content)
        clean = re.sub(r'\s+', ' ', clean).strip()
        print(f"=== ID: {tid} ===")
        print(clean[:1500])
        print()
