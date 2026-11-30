import json
from PIL import Image
import numpy as np

img = Image.open("puzzles/gsmg_5btc/puzzle.png").convert("RGB")
arr = np.array(img)
cell_w = 1048.0 / 14.0
cell_h = 1047.0 / 14.0

with open("puzzles/gsmg_5btc/bloques_salphaseion.json") as f:
    soup = json.load(f)
dbbi = soup["dbbi"]
M91 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"

lower_coords = [(r, c) for r in range(14) for c in range(14) if r > c]
upper_coords = [(r, c) for r in range(14) for c in range(14) if r < c]
dbbi_map = {coord: dbbi[i] for i, coord in enumerate(lower_coords)}
m91_map = {coord: M91[i] for i, coord in enumerate(upper_coords)}

print("=== CENTERED 8x8 CHESSBOARD IN 14x14 GENESIS (rows 3..10, cols 3..10) ===")
# 8x8 = 64 cells! (The exact size of 64 bytes = tail_64 = HALF + LUCY keys!)

board_8x8_colors = []
for r in range(3, 11):
    row_str = ""
    for c in range(3, 11):
        cx = int((c + 0.5) * cell_w)
        cy = int((r + 0.5) * cell_h)
        pix = arr[cy, cx]
        R, G, B = int(pix[0]), int(pix[1]), int(pix[2])
        col = "."
        if R > 180 and G > 180 and B < 120:
            col = "Y"
        elif B > 150 and R < 120 and G < 120:
            col = "B"
        elif R == 254 and G == 254 and B == 254:
            col = "W"
        row_str += col + " "
        board_8x8_colors.append((r, c, col))
    print(f"Row {r:2d}: {row_str}")

colored_in_8x8 = [x for x in board_8x8_colors if x[2] != "."]
print(f"\nTotal colored cells inside centered 8x8: {len(colored_in_8x8)}")
for r, c, col in colored_in_8x8:
    ch = dbbi_map.get((r, c), m91_map.get((r, c), "DIAG"))
    print(f"  ({r}, {c}) col={col} ch='{ch}'")
