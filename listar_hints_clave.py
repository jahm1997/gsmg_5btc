import json

with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\hj_content_sowut-data.js', 'r', encoding='utf-8') as f:
    text = f.read()

prefix = "window.SOWUT="
idx = text.find(prefix)
raw_json = text[idx + len(prefix):].rstrip(';\n ')
data = json.loads(raw_json)

hints = [m for m in data['messages'] if m['cat'] in ('HINT', 'CONFIRM')]
print(f"Total HINT and CONFIRM messages: {len(hints)}")

for h in hints:
    txt = h.get('text', '') or ''
    note = h.get('note', '') or ''
    # filter for keywords of interest
    kw_found = [k for k in ['door', 'zero', 'prime', 'salph', 'command', 'hint', 'friend', 'matrix', 'architect', 'choice', 'half'] if k in txt.lower() or k in note.lower()]
    if kw_found:
        print(f"\n--- [{h['cat']}] ID #{h['id']} | Date: {h['date']} | Tags: {h.get('tags', [])} ---")
        print(f"Text: {txt[:160]}...")
        if note:
            print(f"Note: {note}")

