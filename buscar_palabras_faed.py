import sys
sys.path.append('puzzles/gsmg_5btc')
from formulas.formula_8_faed_tablero_vic_point_to_yin import parsear_tokens_vic, BOARD_MAPPING, FAED

tokens, positions = parsear_tokens_vic(FAED)
full_text = "".join([BOARD_MAPPING.get(t, '?') for t in tokens])

print("Full faed length:", len(full_text))
for word in ["BIT", "REVERSE", "POINT", "YIN", "NOTE", "SOVIET", "HINT", "FOUR", "THEM"]:
    pos = 0
    while True:
        idx = full_text.find(word, pos)
        if idx == -1: break
        print(f"Found '{word}' at token {idx}: {full_text[max(0, idx-10):min(len(full_text), idx+20)]}")
        pos = idx + 1

