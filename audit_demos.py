# -*- coding: utf-8 -*-
import re

with open('puzzles/gsmg_5btc/positive_bitacora.md', 'r', encoding='utf-8') as f:
    bitacora = f.read()

demos = [
    'Demostración 19', 'Demostración 20', 'Demostración 21', 'Demostración 25',
    'Demostración 59', 'Demostración 60', 'Demostración 72', 'Demostración 76',
    'Demostración 114', 'Demostración 115', 'Demostración 116', 'Demostración 117',
    'Demostración 118', 'Demostración 119', 'Demostración 120', 'Demostración 133'
]

for d in demos:
    pos = bitacora.find(d)
    if pos != -1:
        snippet = bitacora[pos:pos+1500]
        print(f"=== {d} ===")
        # print first few lines of snippet
        for line in snippet.splitlines()[:15]:
            print("  ", line[:120])
        print("\n" + "="*50)
