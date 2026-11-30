with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\hj_content_attempts.js', 'r', encoding='utf-8', errors='ignore') as f:
    txt = f.read()

import re
for m in re.finditer(r'our first hint is your last command', txt, re.IGNORECASE):
    pos = m.start()
    print(txt[max(0, pos-200):min(len(txt), pos+600)].replace('\n', ' '))
    print('-'*60)

