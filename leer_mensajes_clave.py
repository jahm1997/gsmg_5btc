import json

with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\hj_content_sowut-data.js', 'r', encoding='utf-8') as f:
    text = f.read()

prefix = "window.SOWUT="
idx = text.find(prefix)
if idx != -1:
    raw_json = text[idx + len(prefix):].rstrip(';\n ')
    data = json.loads(raw_json)
    for target in [66573, 9595, 26875, 8315, 8352, 66898]:
        for m in data['messages']:
            if m['id'] == target:
                print(f"=== MESSAGE {target} ===")
                print("Date:", m.get('timestamp') or m.get('date'))
                print("Text:", m.get('text'))
                print("Note:", m.get('note'))
                print()

