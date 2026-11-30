import sys
sys.path.append('puzzles/gsmg_5btc')
from formulas.formula_8_faed_tablero_vic_point_to_yin import parsear_tokens_vic, BOARD_MAPPING, FAED

tokens, positions = parsear_tokens_vic(FAED)
full_text = "".join([BOARD_MAPPING.get(t, '?') for t in tokens])

print("FAED LENGTH:", len(full_text))
print("="*70)
# Print in blocks of 50 chars
for i in range(0, len(full_text), 50):
    print(f"{i:3d}..{min(i+50, len(full_text)):3d}: {full_text[i:i+50]}")
print("="*70)

