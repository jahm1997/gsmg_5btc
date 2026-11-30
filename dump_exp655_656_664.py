# -*- coding: utf-8 -*-
import re

with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8', errors='ignore') as f:
    mapa = f.read()

def print_section(title, start_str, end_str):
    p1 = mapa.find(start_str)
    if p1 != -1:
        p2 = mapa.find(end_str, p1)
        sub = mapa[p1:p2 if p2 != -1 else p1+4000]
        clean = re.sub(r'<[^>]+>', ' ', sub)
        clean = ' '.join(clean.split())
        print(f"=== {title} ===")
        print(clean)
        print("\n" + "="*60)

print_section("EXP 655 FULL", "exp655-hueco1-sad-board", "exp656-hueco2")
print_section("EXP 656 FULL", "exp656-hueco2", "exp657-hueco3")
print_section("EXP 664 FULL", "Exp 664", "Exp 665")
