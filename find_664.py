# -*- coding: utf-8 -*-
import re

with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8', errors='ignore') as f:
    mapa = f.read()

# Search for Exp 664
pos = 0
while True:
    idx = mapa.find("664", pos)
    if idx == -1: break
    snippet = mapa[max(0, idx-100):min(len(mapa), idx+500)]
    clean = re.sub(r'<[^>]+>', ' ', snippet)
    clean = ' '.join(clean.split())
    print(f"Match at {idx}: {clean}")
    print("-" * 50)
    pos = idx + 10
