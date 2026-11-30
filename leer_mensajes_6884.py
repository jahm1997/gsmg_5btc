import json

with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\hj_content_sowut-data.js', 'r', encoding='utf-8') as f:
    text = f.read()

prefix = "window.SOWUT="
idx = text.find(prefix)
if idx != -1:
    raw_json = text[idx + len(prefix):].rstrip(';\n ')
    data = json.loads(raw_json)
    for m in data['messages']:
        if 6880 <= m['id'] <= 6920:
            print(f"=== MSG {m['id']} ({m.get('timestamp') or m.get('date')}) ===")
            print(m.get('text'))
            if m.get('note'):
                print("Note:", m.get('note'))
            print()

