import re
from pathlib import Path

mapa_path = Path("puzzles/gsmg_5btc/MAPA_GSMG.html")
text = mapa_path.read_text(encoding="utf-8")

matches = [m.start() for m in re.finditer(r'<h4>[^<]*salph_inner[^<]*</h4>', text, re.IGNORECASE)]
for idx in matches:
    print("=== SALPH_INNER BLOCK ===")
    snippet = text[idx:idx+1500]
    clean = re.sub(r'<[^>]+>', ' ', snippet)
    clean = re.sub(r'\s+', ' ', clean).strip()
    print(clean)
