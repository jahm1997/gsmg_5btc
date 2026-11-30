# -*- coding: utf-8 -*-
import re

with open('puzzles/gsmg_5btc/bitacora_p32_evals.txt', 'r', encoding='utf-8') as f:
    text = f.read()

# Find all blocks of "Paso X.XX"
paso_blocks = re.findall(r'(\*\*\s*Evaluación Criptográfica\s*\([^\)]+\):[^\n]+(?:\n[^\n]+){1,6})', text)
print(f"Total cryptographic evaluation blocks found: {len(paso_blocks)}")

unique_pasos = {}
for p in paso_blocks:
    m = re.search(r'Paso\s*([\d\.]+)', p)
    if m:
        p_id = m.group(1)
        if p_id not in unique_pasos:
            unique_pasos[p_id] = p.strip()

print(f"Unique Pasos attacking p32_trailing: {len(unique_pasos)}")
for p_id in sorted(unique_pasos.keys(), key=lambda x: [int(n) for n in x.split('.')]):
    print(f"\n--- PASO {p_id} ---")
    print(unique_pasos[p_id])
