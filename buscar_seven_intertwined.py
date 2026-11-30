with open('puzzles/gsmg_5btc/hj_content_attempts.js', 'r', encoding='utf-8', errors='ignore') as f:
    txt = f.read()

import re
matches = re.findall(r'"id":\s*"([^"]*seven-intertwined[^"]*)"', txt)
print('Intentos con seven intertwined:', matches)
for aid in matches:
    pos = txt.find(aid)
    end = txt.find('\n },\n', pos)
    if end == -1: end = pos + 1500
    print("="*60)
    print("INTENTO:", aid)
    print("="*60)
    print(txt[pos:end])

