# -*- coding: utf-8 -*-
import re

with open('puzzles/gsmg_5btc/positive_bitacora.md', 'r', encoding='utf-8') as f:
    bitacora = f.read()

# Let's find all occurrences of "Evaluación Criptográfica" or "Paso " or "p32_trailing"
lines = bitacora.splitlines()
pasos = []
for i, l in enumerate(lines):
    if 'Evaluación Criptográfica' in l or 'p32_trailing' in l:
        # Check context
        context = '\n'.join(lines[max(0, i-5):min(len(lines), i+8)])
        pasos.append((i+1, l.strip(), context))

print(f"Total occurrences related to p32_trailing/Evaluación in positive_bitacora: {len(pasos)}")

# Let's write unique evaluations attacking p32_trailing to a file
with open('puzzles/gsmg_5btc/bitacora_p32_evals.txt', 'w', encoding='utf-8') as f:
    for line_num, l_str, ctx in pasos:
        if 'p32_trailing' in ctx:
            f.write(f"=== LINE {line_num} ===\n{ctx}\n\n")

print("Wrote bitacora_p32_evals.txt")
