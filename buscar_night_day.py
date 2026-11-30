with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\hj_content_attempts.js', 'r', encoding='utf-8', errors='ignore') as f:
    txt = f.read()

import re
for kw in ["Night turns into day", "Reverse the colors", "yellow into blue"]:
    for m in re.finditer(kw, txt, re.IGNORECASE):
        p = m.start()
        print(txt[max(0, p-100):min(len(txt), p+400)].replace('\n', ' '))
        print('-'*50)

