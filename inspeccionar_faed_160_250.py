import sys
sys.path.append('puzzles/gsmg_5btc')
from formulas.formula_8_faed_tablero_vic_point_to_yin import parsear_tokens_vic, BOARD_MAPPING, FAED

tokens, positions = parsear_tokens_vic(FAED)

print("FAED TOKENS 160 TO 250:")
for idx in range(160, 250):
    tok = tokens[idx]
    ch = BOARD_MAPPING.get(tok, '?')
    print(f"{idx:3d}: {tok:2s} -> {ch}", end="  |  ")
    if (idx - 159) % 5 == 0:
        print()
print("\n" + "="*50)
text_segment = "".join([BOARD_MAPPING.get(tokens[i], '?') for i in range(160, 250)])
print("SEGMENT TEXT:")
print(text_segment)

