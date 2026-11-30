"""
Exp 677: Analisis Riguroso del Straddling Checkerboard de FAED (436 Tokens en Alfabeto de 25 Simbolos)
"""
from collections import Counter
import json

with open("puzzles/gsmg_5btc/bloques_salphaseion.json", "r") as f:
    data = json.load(f)

faed = data["faed"]
dbbi = data["dbbi"]
print(f"FAED len: {len(faed)}, DBBI len: {len(dbbi)}")

# Tokenize with escapes 'g' (digit 6) and 'i' (digit 8)
tokens = []
i = 0
while i < len(faed):
    if faed[i] in ('g', 'i'):
        tokens.append(faed[i:i+2])
        i += 2
    else:
        tokens.append(faed[i])
        i += 1

print(f"Total tokens: {len(tokens)}")
counts = Counter(tokens)
print(f"Unique tokens: {len(counts)} (Expected 25)")

direct_tokens = sorted([t for t in counts if len(t) == 1])
g_tokens = sorted([t for t in counts if t.startswith('g')])
i_tokens = sorted([t for t in counts if t.startswith('i')])

print(f"Direct tokens ({len(direct_tokens)}): {direct_tokens}")
print(f"g-escaped tokens ({len(g_tokens)}): {g_tokens}")
print(f"i-escaped tokens ({len(i_tokens)}): {i_tokens}")

print("\n--- Frecuencia de los 25 Tokens ---")
for tok, c in counts.most_common():
    pct = c / len(tokens) * 100
    print(f"{tok:2s}: {c:3d} ({pct:5.2f}%)")

# Compare frequency of direct vs escaped
direct_count = sum(counts[t] for t in direct_tokens)
g_count = sum(counts[t] for t in g_tokens)
i_count = sum(counts[t] for t in i_tokens)
print(f"\nDirect total: {direct_count} ({direct_count/len(tokens)*100:.1f}%)")
print(f"g-escape total: {g_count} ({g_count/len(tokens)*100:.1f}%)")
print(f"i-escape total: {i_count} ({i_count/len(tokens)*100:.1f}%)")

# Frecuencias en inglés estándar: E T A O I N S H R D L C U M W F G Y P B V K J X Q Z
# Direct tokens represent the most frequent letters!
# Notice: Direct tokens account for 302 of 436 tokens = 69.3%!
# In English, the top 7 letters (E T A O I N S / R) account for ~65-70% of text!
