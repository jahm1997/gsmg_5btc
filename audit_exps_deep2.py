# -*- coding: utf-8 -*-
import re

with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8', errors='ignore') as f:
    mapa = f.read()

# Let's extract full text for exp 655, 656, 659, 664
for exp_id in ['exp655', 'exp656', 'exp659', 'Exp 664', 'Exp 624', 'Exp 626', 'Exp 629', 'Exp 631', 'Exp 662']:
    pos = mapa.find(exp_id)
    if pos != -1:
        snippet = mapa[pos:pos+3500]
        clean = re.sub(r'<[^>]+>', ' ', snippet)
        clean = ' '.join(clean.split())
        print(f"=== {exp_id} ===")
        print(clean[:1500])
        print("\n" + "="*50)
