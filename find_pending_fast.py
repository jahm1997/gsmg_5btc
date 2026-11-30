# -*- coding: utf-8 -*-
import re

with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8', errors='ignore') as f:
    mapa_lines = f.readlines()

with open('puzzles/gsmg_5btc/positive_bitacora.md', 'r', encoding='utf-8', errors='ignore') as f:
    bit_lines = f.readlines()

print("=== PENDING / OPEN IN MAPA_GSMG ===")
for i, l in enumerate(mapa_lines):
    if 'ct_p32_trailing' in l or 'p32_trailing' in l:
        if any(w in l.lower() for w in ['abierto', 'pendiente', 'frente', 'hipótesis', 'hipotesis', 'ruta 1', 'hueco']):
            clean = re.sub(r'<[^>]+>', ' ', l).strip()
            print(f"L{i+1}: {clean[:160]}")

print("\n=== PENDING / OPEN IN POSITIVE_BITACORA ===")
for i, l in enumerate(bit_lines):
    if 'ct_p32_trailing' in l or 'p32_trailing' in l:
        if any(w in l.lower() for w in ['abierto', 'pendiente', 'frente', 'hipótesis', 'hipotesis', 'gate 2', 'vía']):
            print(f"L{i+1}: {l.strip()[:160]}")
