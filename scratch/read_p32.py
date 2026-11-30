import re
from pathlib import Path

mapa_path = Path("puzzles/gsmg_5btc/MAPA_GSMG.html")
text = mapa_path.read_text(encoding="utf-8")

matches = [m.start() for m in re.finditer(r'ct_p32_trailing', text)]
for idx in matches[:4]:
    print("=== CT_P32_TRAILING ===")
    snippet = text[idx-50:idx+1200]
    clean = re.sub(r'<[^>]+>', ' ', snippet)
    clean = re.sub(r'\s+', ' ', clean).strip()
    print(clean)
