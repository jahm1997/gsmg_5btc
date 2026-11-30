# -*- coding: utf-8 -*-
import re
import json

with open('puzzles/gsmg_5btc/extracted_p32_cards.txt', 'r', encoding='utf-8') as f:
    cards_text = f.read()

with open('puzzles/gsmg_5btc/positive_bitacora.md', 'r', encoding='utf-8') as f:
    bitacora_text = f.read()

with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8', errors='ignore') as f:
    mapa_text = f.read()

print("Analyzing MAPA_GSMG.html and positive_bitacora.md for ct_p32_trailing...")

# 1. Exact experiments in MAPA_GSMG and positive_bitacora targeting ct_p32_trailing.txt
# Let's search MAPA for every experiment that mentions p32_trailing or b45a5e3d827593ca
# Let's extract full experiment text for each
exp_pattern = re.compile(r'(Exp\s*\d+[a-zA-Z]?[^<\n\r]+)', re.IGNORECASE)

# Let's find all occurrences of Exp XXX that are associated with p32_trailing
exps_found = {}
# Find all <div class="exp... or <div class="h">...Exp... or similar
exp_sections = re.findall(r'(<div class=[\'"](?:h|exp|subexp)[\'"][^>]*>.*?</div>.*?)(?=(?:<div class=[\'"](?:h|exp|subexp)[\'"]|\Z))', mapa_text, re.DOTALL | re.IGNORECASE)

print(f"Total experiment/header sections in MAPA: {len(exp_sections)}")
for s in exp_sections:
    if any(k in s for k in ['p32_trailing', 'ct_p32_trailing', 'b45a5e3d827593ca']):
        m = re.search(r'Exp\s*(\d+[a-zA-Z]?)\b', s, re.IGNORECASE)
        if m:
            exp_id = m.group(1)
            clean_s = re.sub(r'<[^>]+>', ' ', s)
            clean_s = ' '.join(clean_s.split())
            exps_found[exp_id] = clean_s

print(f"Unique experiments directly associated with p32_trailing in MAPA: {len(exps_found)}")
for exp_id in sorted(exps_found.keys(), key=lambda x: int(re.search(r'\d+', x).group())):
    txt = exps_found[exp_id]
    print(f"\n--- Exp {exp_id} ---")
    print(txt[:400] + "...")

# Also search positive_bitacora for experiments or pasos targeting p32_trailing
print("\n=== POSITIVE BITACORA ANALYSIS ===")
# Find all "Paso X.XX", "Demostración XX", or "Exp" targeting p32_trailing
bitacora_blocks = re.split(r'\n(?=#{1,4}\s|\d+\.\s|\*\*\s*Paso|\bDemostración\b)', bitacora_text)
b_p32_blocks = []
for b in bitacora_blocks:
    if any(k in b for k in ['ct_p32_trailing', 'p32_trailing', 'b45a5e3d827593ca']):
        b_p32_blocks.append(b)

print(f"Total blocks in bitacora mentioning p32_trailing: {len(b_p32_blocks)}")
for b in b_p32_blocks[:15]:
    lines = b.strip().splitlines()
    header = lines[0] if lines else ""
    print(f"Header: {header[:100]} | Lines: {len(lines)}")
