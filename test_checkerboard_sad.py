import json

with open("puzzles/gsmg_5btc/bloques_salphaseion.json") as f:
    soup = json.load(f)
faed = soup["faed"]

tokens = []
idx = 0
while idx < len(faed):
    c = faed[idx]
    if c in ("g", "i"):
        tokens.append(c + faed[idx+1])
        idx += 2
    else:
        tokens.append(c)
        idx += 1

row0_cols = ['a', 'b', 'c', 'd', 'e', 'f', 'h']
row1_cols = [f"g{c}" for c in "abcdefghi"]
row2_cols = [f"i{c}" for c in "abcdefghi"]
board_order = row0_cols + row1_cols + row2_cols
assert len(board_order) == 25

base_vic = "FUBCDORALETHINGKYMVPSJQZXW"

for missing in ['J', 'Q', 'Z', 'X', 'W']:
    letters = [ch for ch in base_vic if ch != missing]
    assert len(letters) == 25
    
    # 1. Direct row-by-row mapping
    mapping = {tok: ch for tok, ch in zip(board_order, letters)}
    decoded = "".join(mapping[tok] for tok in tokens)
    print(f"\n[Missing {missing} - Direct row-by-row]")
    print(f"Decoded (first 80 chars): {decoded[:80]}")
    
    # 2. What if Row 0 is ALETHIN?
    # In ALETHIN: A, L, E, T, H, I, N (7 letters)
    alethin_letters = [ch for ch in "ALETHIN" if ch != missing]
    rem_letters = [ch for ch in base_vic if ch not in "ALETHIN" and ch != missing]
    if len(alethin_letters) == 7 and len(rem_letters) == 18:
        full_25 = alethin_letters + rem_letters
        mapping2 = {tok: ch for tok, ch in zip(board_order, full_25)}
        decoded2 = "".join(mapping2[tok] for tok in tokens)
        print(f"[Missing {missing} - Row 0 ALETHIN]")
        print(f"Decoded2 (first 80 chars): {decoded2[:80]}")
    
    # 3. What if Row 0 is FUBCDOR?
    fubcdor_letters = [ch for ch in "FUBCDOR" if ch != missing]
    rem_fub = [ch for ch in base_vic if ch not in "FUBCDOR" and ch != missing]
    if len(fubcdor_letters) == 7 and len(rem_fub) == 18:
        full_fub = fubcdor_letters + rem_fub
        mapping3 = {tok: ch for tok, ch in zip(board_order, full_fub)}
        decoded3 = "".join(mapping3[tok] for tok in tokens)
        print(f"[Missing {missing} - Row 0 FUBCDOR]")
        print(f"Decoded3 (first 80 chars): {decoded3[:80]}")
