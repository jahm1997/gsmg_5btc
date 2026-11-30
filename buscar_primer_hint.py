import json, re

# Search for "first hint" in hj_docs_CREATOR-INTEL.md and discord messages
with open('puzzles/gsmg_5btc/hj_docs_CREATOR-INTEL.md', 'r', encoding='utf-8') as f:
    c_intel = f.read()

for m in re.finditer(r'.{0,60}first hint.{0,60}', c_intel, re.IGNORECASE):
    print("INTEL:", m.group(0).replace('\n', ' '))

with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\hj_content_sowut-data.js', 'r', encoding='utf-8') as f:
    text = f.read()

prefix = "window.SOWUT="
idx = text.find(prefix)
if idx != -1:
    raw_json = text[idx + len(prefix):].rstrip(';\n ')
    data = json.loads(raw_json)
    for m in data['messages']:
        txt = (m.get('text') or '') + ' ' + (m.get('note') or '')
        if 'first hint' in txt.lower():
            print(f"MSG {m['id']}: {txt[:150]}")

