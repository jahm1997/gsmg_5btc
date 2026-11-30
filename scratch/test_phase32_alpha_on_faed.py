import json

with open('bloques_salphaseion.json', 'r', encoding='utf-8') as f:
    soup_data = json.load(f)

faed = soup_data['faed']

# Tokenize faed
tokens_faed = []
idx = 0
while idx < len(faed):
    c = faed[idx]
    if c in ('g', 'i') and idx + 1 < len(faed):
        tokens_faed.append(c + faed[idx+1])
        idx += 2
    else:
        tokens_faed.append(c)
        idx += 1

assert len(tokens_faed) == 436

# Board order:
# Row 0 (7): a, b, c, d, e, f, h
# Row 1 (9): ga, gb, gc, gd, ge, gf, gg, gh, gi
# Row 2 (9): ia, ib, ic, id, ie, if, ig, ih, ii
row0_toks = ['a', 'b', 'c', 'd', 'e', 'f', 'h']
row1_toks = [f"g{c}" for c in "abcdefghi"]
row2_toks = [f"i{c}" for c in "abcdefghi"]
board_order_toks = row0_toks + row1_toks + row2_toks

# Alphabets from Phase 3.2:
# 1. "FUBCDORA.LETHINGKYMVPS.JQZXW" -> 25 letters without punctuation and omitting one letter (e.g. J or Q or Z)
# Let's extract 25 letters:
p32_raw = "FUBCDORALETHINGKYMVPSJQZXW" # 26 letters
alphas_to_test = []

# Try omitting each of J, Q, X, Z
for omit in ['J', 'Q', 'X', 'Z']:
    a = [c for c in p32_raw if c != omit]
    alphas_to_test.append((f"p32_omit_{omit}", "".join(a)))

# Also try starting with top row letters:
# In Phase 3.2, top row had 8 letters: F, U, B, C, D, O, R, A
# Here top row has 7 letters: FUBC DOR? or FUBCDOR?
alphas_to_test.append(("fubcdor_7", "FUBCDORA.LETHINGKYMVPSJQZXW"[:25]))

# Decode and inspect Sector 3a and Sector 3b
s3a = tokens_faed[306:370]
s3b = tokens_faed[372:436]

for name, alpha in alphas_to_test:
    tbl = {t: ch for t, ch in zip(board_order_toks, alpha)}
    dec_full = "".join(tbl.get(t, '?') for t in tokens_faed)
    dec_3a = "".join(tbl.get(t, '?') for t in s3a)
    dec_3b = "".join(tbl.get(t, '?') for t in s3b)
    
    print(f"\n--- Alphabet: {name} ({alpha}) ---")
    print(f"Decoded 3a (64): {dec_3a}")
    print(f"Decoded 3b (64): {dec_3b}")
    print(f"Full first 100: {dec_full[:100]}")
