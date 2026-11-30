import re

with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8') as f:
    content = f.read()

print("Longitud total:", len(content))
for m in re.finditer(r'<div class="col[^"]*"[^>]*>', content):
    pos = m.start()
    print("Match at:", pos)
    print(content[pos:pos+100])
    print("-" * 50)

