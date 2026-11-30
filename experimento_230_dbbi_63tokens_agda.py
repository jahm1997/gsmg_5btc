import json

with open('puzzles/gsmg_5btc/bloques_salphaseion.json') as f:
    data = json.load(f)

dbbi = data['dbbi']
agda = "agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadedde"

print(f"Len dbbi: {len(dbbi)}")
print(f"Len agda: {len(agda)}")

# Parse dbbi with b and e as straddlers
tokens = []
i = 0
while i < len(dbbi):
    c = dbbi[i]
    if c in ('b', 'e'):
        if i + 1 < len(dbbi):
            tokens.append(dbbi[i:i+2])
            i += 2
        else:
            tokens.append(c)
            i += 1
    else:
        tokens.append(c)
        i += 1

print(f"Tokens dbbi len: {len(tokens)}")
assert len(tokens) == len(agda) == 63

print("--- ALINEACIÓN DE LOS 63 TOKENS DE DBBI CON LOS 63 SÍMBOLOS DE AGDA ---")
for idx, (t, a) in enumerate(zip(tokens, agda)):
    print(f"  [{idx:2d}] token_dbbi={t:<3} | agda={a}")

# ¿Qué pasa si 'agda' actúa como la clave o selector de los 63 tokens?
# O si mapeamos los 19 tokens únicos a caracteres?
from collections import Counter
counts = Counter(tokens)
print(f"\nTotal tokens unicos: {len(counts)}")
for t, c in counts.most_common():
    print(f"  Token '{t}': {c} veces")

