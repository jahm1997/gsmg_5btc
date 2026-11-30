import re
from pathlib import Path

mapa_path = Path("puzzles/gsmg_5btc/MAPA_GSMG.html")
text = mapa_path.read_text(encoding="utf-8")

m = re.search(r'id=["\']balance["\'][^>]*>(.*?)(?=</div>\s*</div>\s*<div class="band"|\Z)', text, re.DOTALL)
if m:
    content = m.group(1)
    clean = re.sub(r'<[^>]+>', ' ', content)
    clean = re.sub(r'\s+', ' ', clean).strip()
    print("=== BALANCE COMPLETO ===")
    print(clean[1000:3000])
