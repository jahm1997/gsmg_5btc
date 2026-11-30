import json

with open("c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/hj_content_sowut-data.js", "r", encoding="utf-8") as f:
    text = f.read()

prefix = "window.SOWUT="
idx = text.find(prefix)
raw_json = text[idx + len(prefix):].rstrip(";\n ")
data = json.loads(raw_json)

for m in data["messages"]:
    if 66550 <= m["id"] <= 66600:
        print(f"ID {m['id']} ({m.get('date', '')}):")
        print(f"  TEXT: {m.get('text', '')}")
        if m.get('note'):
            print(f"  NOTE: {m.get('note')}")
        print("=" * 50)

