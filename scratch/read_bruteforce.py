import re
from pathlib import Path

mapa_path = Path("puzzles/gsmg_5btc/MAPA_GSMG.html")
text = mapa_path.read_text(encoding="utf-8")

matches = [m.start() for m in re.finditer(r'bruteforce:\s*\{', text)]
for idx in matches:
    print("=== BRUTEFORCE SECTION ===")
    snippet = text[idx:idx+1500]
    print(snippet)
