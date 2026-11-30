import re
from pathlib import Path

mapa_path = Path("puzzles/gsmg_5btc/MAPA_GSMG.html")
text = mapa_path.read_text(encoding="utf-8")

# Buscar divs con ids especificos o clases
target_ids = ["ing1", "ing2", "ing3", "ing4", "shabef", "salph", "cosmic", "dbbi", "faed", "anstoo", "yin"]

for tid in target_ids:
    m = re.search(r'id=["\']' + tid + r'["\'][^>]*>(.*?)(?=<div class="n|<div class="law"|<div class="row"|id="ing|\Z)', text, re.DOTALL)
    if m:
        content = m.group(1)
        clean = re.sub(r'<[^>]+>', ' ', content)
        clean = re.sub(r'\s+', ' ', clean).strip()
        print(f"=== ID: {tid} ===")
        print(clean[:600])
        print()
