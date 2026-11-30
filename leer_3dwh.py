with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\hj_docs_WALKTHROUGH.md', 'r', encoding='utf-8', errors='ignore') as f:
    txt = f.read()

import re
pos = txt.find('3DwhQfht5HKBKXBFpoGzSkzmjeGKiDK')
if pos != -1:
    print(txt[pos-200:pos+800])

