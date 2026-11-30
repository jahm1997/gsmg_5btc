with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\hj_content_attempts.js', 'r', encoding='utf-8', errors='ignore') as f:
    txt = f.read()

import re
matches = [m.start() for m in re.finditer(r'"title":\s*"[^"]*yinyang[^"]*"', txt, re.IGNORECASE)]
print(f"Titles matching yinyang: {len(matches)}")
for pos in matches[:8]:
    print(txt[pos:pos+300].replace('\n', ' '))
    print('-'*50)

