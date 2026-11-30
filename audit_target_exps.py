# -*- coding: utf-8 -*-
import re

with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8', errors='ignore') as f:
    mapa = f.read()

target_exps = ['442', '443', '444', '447', '448', '450', '451', '458', '459', '460', '462', '464',
               '655', '656', '659', '664', '665', '666', '667', '668', '669', '670', '671']

for exp_num in target_exps:
    pattern = re.compile(rf'(Exp\s*{exp_num}\b[^<\n\r]+)', re.IGNORECASE)
    matches = list(pattern.finditer(mapa))
    print(f"==================================================")
    print(f"EXPERIMENT {exp_num}: Found {len(matches)} occurrences")
    for m in matches:
        start = max(0, m.start() - 50)
        end = min(len(mapa), m.start() + 1200)
        snippet = mapa[start:end]
        # clean html tags
        clean = re.sub(r'<[^>]+>', ' ', snippet)
        clean = ' '.join(clean.split())
        print(f"Context: {clean[:400]}")
        print("...")
