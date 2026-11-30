import re
from pathlib import Path

mapa_path = Path("puzzles/gsmg_5btc/MAPA_GSMG.html")
text = mapa_path.read_text(encoding="utf-8")

matches = [m.start() for m in re.finditer(r'Qué podría ser', text)]
for idx in matches:
    print("=== FAQ BLOCK ===")
    snippet = text[idx-30:idx+800]
    clean = re.sub(r'<[^>]+>', ' ', snippet)
    clean = re.sub(r'\s+', ' ', clean).strip()
    print(clean)
