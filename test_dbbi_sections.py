import json
from PIL import Image
import numpy as np

img = Image.open("puzzles/gsmg_5btc/puzzle.png").convert("RGB")
arr = np.array(img)
cell_w = 1048.0 / 14.0
cell_h = 1047.0 / 14.0

with open("puzzles/gsmg_5btc/bloques_salphaseion.json") as f:
    soup = json.load(f)
M91 = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"

upper_coords = [(r, c) for r in range(14) for c in range(14) if r < c]

print("=== YANG COLORED CELLS IN M91 (0..90) ===")
for idx, (r, c) in enumerate(upper_coords):
    cx = int((c + 0.5) * cell_w)
    cy = int((r + 0.5) * cell_h)
    pix = arr[cy, cx]
    R, G, B = int(pix[0]), int(pix[1]), int(pix[2])
    col = None
    if R > 180 and G > 180 and B < 120:
        col = "Y"
    elif B > 150 and R < 120 and G < 120:
        col = "B"
    elif R == 254 and G == 254 and B == 254:
        col = "FEFEFE"
    
    if col:
        section = "PREFIX (0..20)" if idx < 21 else ("YOUWON (21..26)" if idx < 27 else f"TAIL_64 (27..90, off={idx-27})")
        print(f"Index {idx:2d}: col={col:6s} coord=({r:2d},{c:2d}) ch='{M91[idx]}' | {section}")
