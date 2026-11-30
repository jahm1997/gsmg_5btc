import json

with open("puzzles/gsmg_5btc/hj_content_sowut-data.js", "r", encoding="utf-8") as f:
    text = f.read()

prefix = "window.SOWUT="
idx = text.find(prefix)
raw_json = text[idx + len(prefix):].rstrip(";\n ")
data = json.loads(raw_json)

print("Total messages:", len(data["messages"]))
keywords = ["first hint", "last command", "command", "salph", "anstoo", "thispassword", "enter", "two hours", "2 hours"]
for m in data["messages"]:
    txt = m.get("text", "")
    note = m.get("note", "")
    full = (txt + " " + note).lower()
    for kw in keywords:
        if kw in full:
            print(f"ID {m['id']} ({m.get('date', '')}): kw={kw}")
            print(f"  TEXT: {txt[:200]}")
            if note:
                print(f"  NOTE: {note[:200]}")
            print("-" * 50)
            break

