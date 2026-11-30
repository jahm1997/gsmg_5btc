import re
from pathlib import Path

mapa_path = Path("puzzles/gsmg_5btc/MAPA_GSMG.html")
text = mapa_path.read_text(encoding="utf-8")

matches = [m.start() for m in re.finditer(r'secretos5:\s*\{', text)]
for idx in matches:
    print("=== SECRETOS 5 SECTION ===")
    snippet = text[idx:idx+2500]
    print(snippet)
