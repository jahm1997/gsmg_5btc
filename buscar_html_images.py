import os

for f in ['gsmg_home.html', 'gsmg_puzzle.html', 'theseedisplanted.html']:
    p = os.path.join(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc', f)
    if os.path.exists(p):
        with open(p, 'r', encoding='utf-8', errors='ignore') as fp:
            txt = fp.read()
        print(f, 'len:', len(txt))
        # check if webp or base64
        print('  webp in txt:', 'webp' in txt)
        print('  jpeg in txt:', 'jpeg' in txt or 'jpg' in txt)
        print('  data:image in txt:', 'data:image' in txt)

