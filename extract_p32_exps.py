# -*- coding: utf-8 -*-
import re
import os

with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8', errors='ignore') as f:
    mapa = f.read()

# Split by card or experiment markers
cards = re.split(r'<div class="card"|<div class="h">', mapa)
print(f"Total cards/sections in MAPA: {len(cards)}")

p32_cards = []
for idx, card in enumerate(cards):
    if any(k in card for k in ['p32_trailing', 'ct_p32_trailing', 'b45a5e3d827593ca']):
        p32_cards.append(card)

print(f"Cards mentioning p32_trailing: {len(p32_cards)}")

out_lines = []
for idx, card in enumerate(p32_cards):
    clean = re.sub(r'<[^>]+>', ' ', card)
    clean = ' '.join(clean.split())
    # find any Exp number
    exp_nums = re.findall(r'Exp\s*(\d+[a-zA-Z]?)', clean, re.IGNORECASE)
    out_lines.append(f"--- CARD {idx+1} [Exps: {', '.join(exp_nums) if exp_nums else 'None'}] ---")
    out_lines.append(clean[:1000])
    out_lines.append("\n")

with open('puzzles/gsmg_5btc/extracted_p32_cards.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(out_lines))

print("Wrote extracted_p32_cards.txt")
