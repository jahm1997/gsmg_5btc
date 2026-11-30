with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\hj_content_attempts.js', 'r', encoding='utf-8', errors='ignore') as f:
    txt = f.read()

import re
pos = 0
while True:
    pos = txt.find('"id": "salph-', pos)
    if pos == -1:
        break
    print(txt[pos:pos+2500])
    print('='*60)
    pos += 10

