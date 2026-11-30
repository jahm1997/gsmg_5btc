import json, re

with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\hj_content_sowut-data.js', 'r', encoding='utf-8') as f:
    text = f.read()

prefix = "window.SOWUT="
idx = text.find(prefix)
if idx != -1:
    raw_json = text[idx + len(prefix):].rstrip(';\n ')
    data = json.loads(raw_json)
    for m in data['messages']:
        if m['id'] == 8000:
            print("Message 8000 full text:")
            print(m['text'])
            print("\nNote:")
            print(m['note'])
            break
