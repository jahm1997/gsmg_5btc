import os

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
fpath = os.path.join(BASE_DIR, 'hj_docs_CREATOR-LOG.md')

with open(fpath, 'r', encoding='utf-8', errors='ignore') as f:
    text = f.read()

lines = text.splitlines()

for i, l in enumerate(lines):
    if "39224" in l or "39237" in l or "yingyang" in l or "yinyang" in l:
        for j in range(max(0, i-5), min(len(lines), i+6)):
            print(lines[j])
        print("="*60)

