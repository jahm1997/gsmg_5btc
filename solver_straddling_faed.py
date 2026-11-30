import json
import itertools
from collections import Counter

d = json.load(open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/bloques_salphaseion.json'))
faed = d['faed']

# Symbols in faed
symbols_9 = "abcdefghi"
markers = ('g', 'i')
non_markers = [s for s in symbols_9 if s not in markers] # 7 symbols: a, b, c, d, e, f, h

print(f"Non-markers (7 symbols): {non_markers}")
print(f"Markers (2 symbols): {markers}")

# If g and i are markers:
# Parse faed into tokens:
# A token is:
# - If current char not in markers -> 1-char token
# - If current char in markers -> 2-char token (current + next)

tokens = []
i = 0
errors = 0
while i < len(faed):
    ch = faed[i]
    if ch not in markers:
        tokens.append(ch)
        i += 1
    else:
        if i + 1 < len(faed):
            tokens.append(faed[i:i+2])
            i += 2
        else:
            tokens.append(ch)
            i += 1
            errors += 1

print(f"\nTotal tokens parsed: {len(tokens)} (de 570 caracteres)")
c_tokens = Counter(tokens)
print(f"Total tokens únicos: {len(c_tokens)}")
print("\nTop 15 tokens más frecuentes:")
for tok, count in c_tokens.most_common(15):
    print(f"  '{tok}': {count} veces")

# Check if number of unique tokens fits in 26 letters:
print(f"\n¿Cuántos tokens únicos hay?: {len(c_tokens)}")
print("Lista de todos los tokens encontrados:")
print(sorted(c_tokens.keys()))

