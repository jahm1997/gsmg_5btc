# Color analysis of s0 (YOUWON, middle 44, DESK)
from PIL import Image
import numpy as np
from pathlib import Path
from collections import Counter

BASE_DIR = Path("puzzles/gsmg_5btc")
png_path = BASE_DIR / "gsmg_repo" / "puzzle.png"
img = np.array(Image.open(png_path).convert("RGB"))
r, g, b = img[..., 0].astype(int), img[..., 1].astype(int), img[..., 2].astype(int)
rojo = (r > 150) & (g < 90) & (b < 90)
filas_rojas = np.where(rojo.mean(axis=1) > 0.5)[0]
img_top = img[:filas_rojas.min()] if len(filas_rojas) else img
h, w = img_top.shape[:2]
n = 14
ch, cw = h / n, w / n

color_map = {
    (0, 0, 0): "B",
    (255, 255, 255): "W",
    (254, 254, 254): "X",
    (63, 72, 204): "A",
    (255, 242, 0): "Y",
}
mask = np.empty((n, n), dtype=object)
for i in range(n):
    for j in range(n):
        patch = img_top[int(round(i * ch)):int(round((i + 1) * ch)),
                        int(round(j * cw)):int(round((j + 1) * cw))]
        vals, cnts = np.unique(patch.reshape(-1, 3), axis=0, return_counts=True)
        dom = tuple(int(x) for x in vals[cnts.argmax()])
        code = color_map[dom]
        mask[i, j] = code

M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
DIAG14 = "FUBCDORA.LETHI"

# Grid M
M = [["." for _ in range(14)] for _ in range(14)]
for i in range(14): M[i][i] = DIAG14[i]
idx_m = 0
for r_i in range(14):
    for c_i in range(r_i + 1, 14):
        M[r_i][c_i] = M91[idx_m]
        idx_m += 1
idx_d = 0
for c_i in range(13):
    for r_i in range(c_i + 1, 14):
        M[r_i][c_i] = DBBI[idx_d]
        idx_d += 1

# Extract pairs and colors
pairs = []
for r_i in range(14):
    for c_i in range(r_i + 1, 14):
        u_val = ord(M[r_i][c_i].upper()) - ord('A')
        l_val = ord(M[c_i][r_i].lower()) - ord('a')
        ch_b = chr(ord('A') + ((l_val - u_val) % 26))
        # Upper color
        col_up = mask[r_i, c_i]
        # Lower color (transposed)
        col_low = mask[c_i, r_i]
        pairs.append((r_i, c_i, M[r_i][c_i], M[c_i][r_i], ch_b, col_up, col_low))

s0 = "".join(p[4] for p in pairs)
print("s0 len:", len(s0))
print("s0:", s0)

# 1. Colors of YOUWON (indices 21..26)
print("\n--- COLORS OF YOUWON (indices 21..26) ---")
for idx in range(21, 27):
    r_i, c_i, u, l, b, c_up, c_low = pairs[idx]
    print(f"Index {idx:02d}: ({r_i:02d}, {c_i:02d}) -> b='{b}' | UpColor={c_up}, LowColor={c_low}")

# 2. Colors of DESK (indices 71..74)
print("\n--- COLORS OF DESK (indices 71..74) ---")
for idx in range(71, 75):
    r_i, c_i, u, l, b, c_up, c_low = pairs[idx]
    print(f"Index {idx:02d}: ({r_i:02d}, {c_i:02d}) -> b='{b}' | UpColor={c_up}, LowColor={c_low}")

# 3. Colors of Middle (indices 27..70, 44 chars)
print("\n--- COLORS OF MIDDLE (indices 27..70, 44 chars) ---")
mid_up_colors = [pairs[idx][5] for idx in range(27, 71)]
mid_low_colors = [pairs[idx][6] for idx in range(27, 71)]
print("Upper Colors in Middle:", Counter(mid_up_colors))
print("Lower Colors in Middle:", Counter(mid_low_colors))

# Total Upper colors across all 91:
print("\n--- TOTAL UPPER COLORS (91 cells) ---")
print("Prefix (0..20):  ", Counter(p[5] for p in pairs[:21]))
print("YOUWON (21..26): ", Counter(p[5] for p in pairs[21:27]))
print("Middle (27..70): ", Counter(p[5] for p in pairs[27:71]))
print("DESK (71..74):   ", Counter(p[5] for p in pairs[71:75]))
print("Suffix (75..90): ", Counter(p[5] for p in pairs[75:]))
