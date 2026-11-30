with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\hj_content_attempts.js', 'r', encoding='utf-8', errors='ignore') as f:
    txt = f.read()

import re
pos = txt.find('C7')
for m in re.finditer(r'C7|C22', txt):
    p = m.start()
    print(txt[max(0, p-100):min(len(txt), p+250)].replace('\n', ' '))
    print('='*50)

