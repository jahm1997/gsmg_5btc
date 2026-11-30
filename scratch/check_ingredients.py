from pathlib import Path

html = Path("puzzles/gsmg_5btc/MAPA_GSMG.html").read_text(encoding="utf-8")

for tag in ['ing1', 'ing2', 'ing3', 'ing4', 'recipe', 'cosmic']:
    needle = f'id="{tag}"'
    pos = html.find(needle)
    if pos != -1:
        start = html.rfind('<div class=', 0, pos)
        end = html.find('</div>', pos)
        print(f"=== Node {tag} ===")
        print(html[start:end+6])
