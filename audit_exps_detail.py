# -*- coding: utf-8 -*-
import re

with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8', errors='ignore') as f:
    mapa = f.read()

# Let's inspect Exp 458, 459, 460, 462, 464, 655, 656, 664
exps = ['442', '443', '447', '450', '451', '458', '459', '460', '462', '464', '655', '656', '664']
for e in exps:
    pattern = re.compile(rf'(?:Exp\s*{e}\b)(.*?)(?=(?:Exp\s*\d|\Z))', re.DOTALL | re.IGNORECASE)
    m = pattern.search(mapa)
    if m:
        clean = re.sub(r'<[^>]+>', ' ', m.group(0))
        clean = ' '.join(clean.split())
        print(f"=== EXP {e} ===")
        print(clean[:600])
        print("\n")
