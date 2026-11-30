with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\hj_content_attempts.js', 'r', encoding='utf-8', errors='ignore') as f:
    txt = f.read()

import re
matches = [m.start() for m in re.finditer(r'80-byte', txt)]
print(f'Matches for 80-byte: {len(matches)}')
for pos in matches[:5]:
    print(txt[max(0, pos-100):min(len(txt), pos+300)].replace('\n', ' '))
    print('-'*50)

