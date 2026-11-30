import numpy as np
from PIL import Image

# 1. Load grid
img = Image.open('puzzles/gsmg_5btc/puzzle.png').convert('RGB')
arr = np.array(img)
cell_w = 1048.0 / 14.0
cell_h = 1047.0 / 14.0

grid = []
for r in range(14):
    row = []
    for c in range(14):
        cx = int((c + 0.5) * cell_w)
        cy = int((r + 0.5) * cell_h)
        rgb = arr[cy, cx]
        R, G, B = int(rgb[0]), int(rgb[1]), int(rgb[2])
        if R > 180 and G > 180 and B < 120: val = 'Y' # Yellow
        elif B > 150 and R < 120 and G < 120: val = 'U' # Blue
        elif R < 60 and G < 60 and B < 60: val = '0' # Black
        elif R == 254 and G == 254 and B == 254: val = 'F' # FEFEFE
        elif R > 200 and G > 200 and B > 200: val = '1' # White
        else: val = '?'
        row.append(val)
    grid.append(row)

with open('puzzles/gsmg_5btc/sopa_salphaseion_cruda.txt') as f:
    soup = f.read().strip()
p0 = soup.split('z')[0]
dbbi = p0[:91]
print(f'Exact dbbi length: {len(dbbi)}')

# Define 4 orders for Upper Triangle (r < c, 91 cells)
upper_raster = [(r, c) for r in range(14) for c in range(14) if r < c]
upper_columnar = [(r, c) for c in range(14) for r in range(14) if r < c]
upper_diag = [(r, r + d) for d in range(1, 14) for r in range(14 - d)]
upper_antidiag = sorted(upper_raster, key=lambda rc: (rc[0] + rc[1], rc[0]))

orders_upper = {
    'Raster': upper_raster,
    'Columnar': upper_columnar,
    'Diagonal': upper_diag,
    'Antidiagonal': upper_antidiag
}

print('\n=== SAMPLING UPPER TRIANGLE (12 colored cells: 6 Blue, 6 Yellow) ===')
for name, cell_list in orders_upper.items():
    blue_chars = []
    yellow_chars = []
    all_colored = []
    for idx, (r, c) in enumerate(cell_list):
        color = grid[r][c]
        ch = dbbi[idx]
        if color == 'U':
            blue_chars.append(ch)
            all_colored.append((idx, r, c, color, ch))
        elif color == 'Y':
            yellow_chars.append(ch)
            all_colored.append((idx, r, c, color, ch))
    b_str = ''.join(blue_chars)
    y_str = ''.join(yellow_chars)
    tot_str = ''.join(x[4] for x in all_colored)
    print(f'Order {name:12s}: Blue({len(b_str)})="{b_str}" | Yellow({len(y_str)})="{y_str}" | Total="{tot_str}"')

# Define 4 orders for Lower Triangle (r > c, 91 cells)
lower_raster = [(r, c) for r in range(14) for c in range(14) if r > c]
lower_columnar = [(r, c) for c in range(14) for r in range(14) if r > c]
lower_diag = [(c + d, c) for d in range(1, 14) for c in range(14 - d)]
lower_antidiag = sorted(lower_raster, key=lambda rc: (rc[0] + rc[1], rc[0]))

orders_lower = {
    'Raster': lower_raster,
    'Columnar': lower_columnar,
    'Diagonal': lower_diag,
    'Antidiagonal': lower_antidiag
}

print('\n=== SAMPLING LOWER TRIANGLE (12 colored cells: 9 Blue, 3 Yellow, 1 FEFEFE) ===')
for name, cell_list in orders_lower.items():
    blue_chars = []
    yellow_chars = []
    fefefe_chars = []
    for idx, (r, c) in enumerate(cell_list):
        color = grid[r][c]
        ch = dbbi[idx]
        if color == 'U':
            blue_chars.append(ch)
        elif color == 'Y':
            yellow_chars.append(ch)
        elif color == 'F':
            fefefe_chars.append((idx, ch))
    b_str = ''.join(blue_chars)
    y_str = ''.join(yellow_chars)
    f_str = ''.join(x[1] for x in fefefe_chars)
    print(f'Order {name:12s}: Blue({len(b_str)})="{b_str}" | Yellow({len(y_str)})="{y_str}" | FEFEFE="{f_str}"')
