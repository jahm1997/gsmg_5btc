import json, os
from collections import Counter

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
d = json.load(open(os.path.join(BASE_DIR, "bloques_salphaseion.json")))
dbbi = d["dbbi"]
faed = d["faed"]

print("dbbi:", dbbi)
print("Letter counts in dbbi:")
for k, v in Counter(dbbi).most_common():
    print(f"  {k}: {v}")

# Notice:
# 'b': 25
# 'e': 18
# Together: 43 out of 91 (47.25%!)
# This is classic VIC straddler behavior: the straddler digits represent ~50% of all digits!

# Now, if 'b' and 'e' are the straddlers:
# How are the 28 characters of the VIC alphabet mapped?
# What alphabet?
# Let's check:
# Alphabet 1: FUBCDORA.LETHINGKYMVPS.JQZXW
# Alphabet 2: THEMATRIXHASYOU...
# Alphabet 3: ETAOIN SHRDLU...
# Alphabet 4: A B C D E F G H I ...
# Alphabet 5: The Phase 3.2 board rearranged so straddlers are at 'b' and 'e'!

# Let's construct the board where straddlers are 'b' and 'e':
# Non-straddlers (Row 0): 'a', 'c', 'd', 'f', 'g', 'h', 'i' (7 letters)
# Straddler 1 ('b'): row of 9 (ba, bb, bc, bd, be, bf, bg, bh, bi)
# Straddler 2 ('e'): row of 9 (ea, eb, ec, ed, ee, ef, eg, eh, ei)
# Total capacity = 7 + 9 + 9 = 25 characters (or 27 if Row 0 has 9 columns).

# But wait! What pairs actually appear in dbbi starting with 'b' and 'e'?
pairs_b = [dbbi[i:i+2] for i in range(len(dbbi)-1) if dbbi[i] == 'b']
pairs_e = [dbbi[i:i+2] for i in range(len(dbbi)-1) if dbbi[i] == 'e']
print("\nPairs starting with 'b':", Counter(pairs_b))
print("Pairs starting with 'e':", Counter(pairs_e))

