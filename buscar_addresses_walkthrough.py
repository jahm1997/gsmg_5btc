with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\hj_docs_WALKTHROUGH.md', 'r', encoding='utf-8', errors='ignore') as f:
    txt = f.read()

import re
addrs = re.findall(r'1[1-9A-HJ-NP-za-km-z]{25,34}|3[1-9A-HJ-NP-za-km-z]{25,34}|bc1[0-9a-z]{38,59}', txt)
print(f"Total Bitcoin addresses in WALKTHROUGH.md: {len(addrs)}")
for a in sorted(set(addrs)):
    print(" ", a)

