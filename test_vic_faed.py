import json

d = json.load(open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/bloques_salphaseion.json'))
faed = d['faed']

# VIC Alphabet from Phase 3.2:
# "FUBCDORA.LETHINGKYMVPS.JQZXW"
# Length: 28 chars (10 in row 0, 10 in row 1, 8 in row 2) or standard VIC layout
# In VIC:
# Digits 0..9
# Row 0: 8 single digits (no marker), 2 marker digits (e.g. 1 and 4 or other)
# Row 1: 10 letters preceded by marker 1
# Row 2: 10 letters preceded by marker 2

# Let's map a..i to 1..9 or 0..8
# Since faed uses 'a'..'i' (9 symbols), it has 9 symbols (0..8 or 1..9).
print(f"faed tiene {len(faed)} caracteres en {sorted(set(faed))}")

# Top letters in faed:
from collections import Counter
c = Counter(faed)
print("Top letras en faed:", c.most_common())

