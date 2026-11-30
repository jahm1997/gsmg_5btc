# -*- coding: utf-8 -*-
import re
import os

mapa_path = 'puzzles/gsmg_5btc/MAPA_GSMG.html'
bitacora_path = 'puzzles/gsmg_5btc/positive_bitacora.md'

with open(mapa_path, 'r', encoding='utf-8', errors='ignore') as f:
    mapa = f.read()

with open(bitacora_path, 'r', encoding='utf-8', errors='ignore') as f:
    bitacora = f.read()

output = []

output.append("================================================================================")
output.append("1. BUSQUEDA DE EXPERIMENTOS EN MAPA_GSMG.html")
output.append("================================================================================")

# Lets find all lines or blocks where p32_trailing appears
lines = mapa.splitlines()
for idx, line in enumerate(lines):
    if any(k in line for k in ['p32_trailing', 'b45a5e3d827593ca', 'ct_p32_trailing']):
        # Find preceding header
        header = ""
        for back in range(idx, max(0, idx-50), -1):
            if 'class="h"' in lines[back] or 'Exp ' in lines[back] or 'EXP ' in lines[back] or '<h' in lines[back]:
                header = lines[back].strip()
                break
        output.append(f"MAPA Line {idx+1} [Context: {header[:100]}]:\n  {line.strip()[:200]}")

output.append("\n================================================================================")
output.append("2. BUSQUEDA EN positive_bitacora.md")
output.append("================================================================================")

b_lines = bitacora.splitlines()
for idx, line in enumerate(b_lines):
    if any(k in line for k in ['p32_trailing', 'b45a5e3d827593ca', 'ct_p32_trailing']):
        header = ""
        for back in range(idx, max(0, idx-30), -1):
            if b_lines[back].startswith('#'):
                header = b_lines[back].strip()
                break
        output.append(f"BITACORA Line {idx+1} [Header: {header[:80]}]:\n  {line.strip()[:200]}")

output.append("\n================================================================================")
output.append("3. BUSQUEDA DE ACERTIJO, SAD BOARD, 140, FUBCD")
output.append("================================================================================")

terms = ['Raising the stakes', 'fubcd', 'oracle-queen', 'thingky', 'mvps', 'sad board', 'first one seen', 'worth hundred', 'hundred fourty', 'hundred forty']
for t in terms:
    output.append(f"\n--- Term: {t} ---")
    for src_name, src in [('MAPA', lines), ('BITACORA', b_lines)]:
        for idx, line in enumerate(src):
            if t.lower() in line.lower():
                output.append(f"{src_name} Line {idx+1}: {line.strip()[:200]}")

with open('puzzles/gsmg_5btc/audit_summary.txt', 'w', encoding='utf-8') as out_f:
    out_f.write('\n'.join(output))

print(f"Generated audit_summary.txt with {len(output)} records.")
