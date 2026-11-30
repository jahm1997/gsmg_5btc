with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\hj_content_attempts.js', 'r', encoding='utf-8', errors='ignore') as f:
    txt = f.read()

import re
matches = list(re.finditer(r'.{0,40}(?:63 chars|char 64|H1|H2).{0,60}', txt))
print("Matches found:", len(matches))
for m in matches[:5]:
    print(m.group(0).replace(chr(10), ' '))
    print('-'*50)

