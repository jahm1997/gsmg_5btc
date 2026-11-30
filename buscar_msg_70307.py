import json

with open("puzzles/gsmg_5btc/hj_content_sowut-data.js", "r", encoding="utf-8") as f:
    text = f.read()

prefix = "window.SOWUT="
idx = text.find(prefix)
if idx != -1:
    data = json.loads(text[idx + len(prefix):].rstrip(";\n "))
    for m in data["messages"]:
        if m["id"] in [70300, 70301, 70302, 70303, 70304, 70305, 70306, 70307, 70308, 70309]:
            print(f"ID {m['id']}: {m.get('text')}")
            print(f"   Note: {m.get('note')}")
            for r in m.get("replies", []):
                print(f"   Reply {r.get('id')} by {r.get('handle')}: {r.get('text')}")

