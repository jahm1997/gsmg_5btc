# -*- coding: utf-8 -*-
import re

with open('puzzles/gsmg_5btc/MAPA_GSMG.html', 'r', encoding='utf-8', errors='ignore') as f:
    mapa = f.read()

with open('puzzles/gsmg_5btc/positive_bitacora.md', 'r', encoding='utf-8') as f:
    bitacora = f.read()

print("=== PENDING / OPEN HYPOTHESES IN MAPA_GSMG.html ===")
# Search for sections with "p32_trailing" and words like "abierto", "pendiente", "frente", "hipótesis"
matches_mapa = re.findall(r'([^.\n]*?(?:p32_trailing|ct_p32_trailing)[^.\n]*?(?:abiert|pendient|frente)[^.\n]*?\.)', mapa, re.IGNORECASE)
for m in matches_mapa[:10]:
    print("  *", re.sub(r'<[^>]+>', ' ', m).strip())

# Look for specific headers or cards with "abierto" or "pendiente"
p_sections = re.findall(r'(?:Frente abierto|Hipótesis abierta|Pendiente|PENDIENTE|ABIERTO)[^<]{0,100}(?:p32_trailing|ct_p32_trailing)[^<]{0,300}', mapa, re.IGNORECASE)
for p in p_sections[:10]:
    print("  ->", re.sub(r'<[^>]+>', ' ', p).strip())

print("\n=== PENDING / OPEN HYPOTHESES IN positive_bitacora.md ===")
matches_bit = re.findall(r'([^.\n]*?(?:p32_trailing|ct_p32_trailing)[^.\n]*?(?:abiert|pendient|frente|próximo|futuro|línea de ataque)[^.\n]*?\.)', bitacora, re.IGNORECASE)
for m in matches_bit[:15]:
    print("  *", m.strip())

# Search in positive_bitacora for "Estado de los Frentes" or "GATE 2" or "ct_p32_trailing"
gate2_idx = bitacora.find("GATE 2")
if gate2_idx != -1:
    print("\n=== GATE 2 in positive_bitacora ===")
    print(bitacora[gate2_idx:gate2_idx+1500])
