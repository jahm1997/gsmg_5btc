from pathlib import Path

html = Path("puzzles/gsmg_5btc/MAPA_GSMG.html").read_text(encoding="utf-8")

nodes = ['id="dbbi"', 'id="faed"', 'id="salph"', 'id="yinyang"']

for node_id in nodes:
    pos = html.find(node_id)
    if pos != -1:
        start = html.rfind('<div class=', 0, pos)
        end = html.find('</div>', pos)
        print(f"=== Node {node_id} ===")
        print(html[start:end+6])
    else:
        print(f"=== Node {node_id} NOT FOUND ===")
