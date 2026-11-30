# -*- coding: utf-8 -*-
import re

with open('puzzles/gsmg_5btc/positive_bitacora.md', 'r', encoding='utf-8') as f:
    text = f.read()

demos_to_inspect = ['Demostración 164:', 'Demostración 165:', 'Demostración 166:', 'Demostración 169:', 'Demostración 196:', 'Demostración 199:', 'Demostración 200:']

for d in demos_to_inspect:
    pos = text.find(d)
    if pos != -1:
        print(f"==================== {d} ====================")
        snippet = text[pos:pos+2500]
        # print first 35 lines
        lines = snippet.splitlines()[:35]
        for l in lines:
            print(l)
        print("\n")
