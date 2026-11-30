import json, os
from collections import Counter

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
d = json.load(open(os.path.join(BASE_DIR, "bloques_salphaseion.json")))
dbbi = d["dbbi"]

tokens = []
i = 0
straddlers = {'b', 'e'}
while i < len(dbbi):
    c = dbbi[i]
    if c in straddlers and i + 1 < len(dbbi):
        tokens.append(dbbi[i:i+2])
        i += 2
    else:
        tokens.append(c)
        i += 1

print(f"Tokenized dbbi with straddlers (b, e):")
print(f"Total tokens: {len(tokens)}")
print(tokens)
print("\nUnique tokens:", len(set(tokens)))
print(Counter(tokens).most_common())

