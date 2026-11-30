import json

with open("c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/hj_content_sowut-data.js", "r", encoding="utf-8") as f:
    text = f.read()

prefix = "window.SOWUT="
idx = text.find(prefix)
raw_json = text[idx + len(prefix):].rstrip(";\n ")
data = json.loads(raw_json)

for m in data["messages"]:
    txt = m.get("text", "")
    note = m.get("note", "")
    full = (txt + " " + note).lower()
    if "friend" in full:
        print(f"ID {m['id']} ({m.get('date', '')}):")
        print(f"  TEXT: {txt}")
        if note:
            print(f"  NOTE: {note}")
        print("=" * 50)

