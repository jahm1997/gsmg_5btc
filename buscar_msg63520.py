import json

with open("puzzles/gsmg_5btc/hj_content_sowut-data.js", "r", encoding="utf-8") as f:
    text = f.read()

prefix = "window.SOWUT="
idx = text.find(prefix)
if idx != -1:
    data = json.loads(text[idx + len(prefix):].rstrip(";\n "))
    for m in data["messages"]:
        s = json.dumps(m)
        if "63520" in s or "SENDTHE" in s.upper() or "38" in s:
            txt = (m.get("text") or "") + " " + (m.get("note") or "")
            print(f"ID {m['id']}: {txt}")
            for r in m.get("replies", []):
                print(f"  Reply {r.get('id')} by {r.get('handle')}: {r.get('text')}")

