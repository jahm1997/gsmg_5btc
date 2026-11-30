with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\hj_docs_CREATOR-INTEL.md', 'r', encoding='utf-8', errors='ignore') as f:
    txt = f.read()

import re
for m in re.finditer(r'first hint', txt, re.IGNORECASE):
    pos = m.start()
    print(txt[max(0, pos-100):min(len(txt), pos+300)])
    print('='*50)

