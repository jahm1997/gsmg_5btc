import json

with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\hj_content_sowut-data.js', 'r', encoding='utf-8') as f:
    text = f.read()

prefix = 'window.SOWUT='
idx = text.find(prefix)
if idx != -1:
    data = json.loads(text[idx + len(prefix):].rstrip(';\n '))
    for m in data['messages']:
        txt = (m.get('text') or '') + ' ' + (m.get('note') or '')
        if 'zero' in txt.lower():
            print(f"ID {m['id']} (date: {m.get('date')}): {txt}\n")

