import json

with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\hj_content_sowut-data.js', 'r', encoding='utf-8') as f:
    text = f.read()

prefix = "window.SOWUT="
idx = text.find(prefix)
if idx != -1:
    raw_json = text[idx + len(prefix):].rstrip(';\n ')
    data = json.loads(raw_json)
    print(f"Total messages in sowut: {len(data['messages'])}")
    for m in data['messages']:
        txt = (m.get('text') or '') + ' ' + (m.get('note') or '')
        if any(w in txt.lower() for w in ['friend', 'close', 'colleague', 'skill']):
            print(f"ID {m['id']}: {txt[:200]}")
