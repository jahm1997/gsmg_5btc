import re
from pathlib import Path

mapa_path = Path("puzzles/gsmg_5btc/MAPA_GSMG.html")
text = mapa_path.read_text(encoding="utf-8")

# Ver la explicacion completa de cosmic y salph y por que fallaron las rutas literales
for tid in ["cosmic", "salph", "ing4", "dbbi", "faed"]:
    m = re.search(r'id=["\']' + tid + r'["\'][^>]*>(.*?)(?=<div class="n|<div class="law"|<div class="row"|id="ing|\Z)', text, re.DOTALL)
    if m:
        content = m.group(1)
        clean = re.sub(r'<[^>]+>', ' ', content)
        clean = re.sub(r'\s+', ' ', clean).strip()
        print(f"=== FULL ID: {tid} ===")
        print(clean)
        print()
