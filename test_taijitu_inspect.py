import json
from PIL import Image
import numpy as np

img = Image.open("puzzles/gsmg_5btc/puzzle.png").convert("RGB")
arr = np.array(img)
cell_w = 1048.0 / 14.0
cell_h = 1047.0 / 14.0

def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

lower_coords = [(r, c) for r in range(14) for c in range(14) if r > c]
upper_coords = [(r, c) for r in range(14) for c in range(14) if r < c]

colored_lower = []
for idx, (r, c) in enumerate(lower_coords):
    cx = int((c + 0.5) * cell_w)
    cy = int((r + 0.5) * cell_h)
    pix = arr[cy, cx]
    R, G, B = int(pix[0]), int(pix[1]), int(pix[2])
    if (R > 180 and G > 180 and B < 120) or (B > 150 and R < 120 and G < 120):
        # 1-based index in lower triangle (1..91)
        idx_1 = idx + 1
        colored_lower.append((idx_1, is_prime(idx_1), (r, c)))

colored_upper = []
for idx, (r, c) in enumerate(upper_coords):
    cx = int((c + 0.5) * cell_w)
    cy = int((r + 0.5) * cell_h)
    pix = arr[cy, cx]
    R, G, B = int(pix[0]), int(pix[1]), int(pix[2])
    if (R > 180 and G > 180 and B < 120) or (B > 150 and R < 120 and G < 120):
        idx_1 = idx + 1
        colored_upper.append((idx_1, is_prime(idx_1), (r, c)))

print("=== COLORED CELLS IN LOWER TRIANGLE (YIN) ===")
print("Indices (1-based in 91):", [x[0] for x in colored_lower])
print("Primes?:", [x[1] for x in colored_lower])

print("\n=== COLORED CELLS IN UPPER TRIANGLE (YANG) ===")
print("Indices (1-based in 91):", [x[0] for x in colored_upper])
print("Primes?:", [x[1] for x in colored_upper])

# Now check full 14x14 grid (1..196)
grid_colored = []
for r in range(14):
    for c in range(14):
        cx = int((c + 0.5) * cell_w)
        cy = int((r + 0.5) * cell_h)
        pix = arr[cy, cx]
        R, G, B = int(pix[0]), int(pix[1]), int(pix[2])
        if (R > 180 and G > 180 and B < 120) or (B > 150 and R < 120 and G < 120):
            idx_196 = r * 14 + c + 1
            grid_colored.append((idx_196, is_prime(idx_196), (r, c)))

print("\n=== COLORED CELLS IN FULL GRID (1..196) ===")
print("Indices (1-based in 196):", [x[0] for x in grid_colored])
print("Primes?:", [x[1] for x in grid_colored])
