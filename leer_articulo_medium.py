with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\Trithemius_Coinmonks_Medium.mhtml', 'r', encoding='utf-8', errors='ignore') as f:
    txt = f.read()

import re
# Remove html tags to see article text
clean = re.sub(r'<[^>]+>', ' ', txt)
clean = re.sub(r'\s+', ' ', clean)
print('Longitud articulo:', len(clean))
print(clean[:3000])

