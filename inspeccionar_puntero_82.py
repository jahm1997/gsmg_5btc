import json
from PIL import Image
import numpy as np

# 1. dbbi
dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
print(f"dbbi[81] (1-based 82): '{dbbi[81]}'")
print(f"dbbi slice around 82: '{dbbi[75:88]}'")

# 2. faed
d = json.load(open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/bloques_salphaseion.json'))
faed = d['faed']
print(f"faed[81] (1-based 82): '{faed[81]}'")
print(f"faed slice around 82: '{faed[75:88]}'")

# 3. puzzle.png
img = Image.open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/puzzle.png').convert('RGB')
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
        if R > 180 and G > 180 and B < 120: val = 'Y'
        elif B > 150 and R < 120 and G < 120: val = 'U'
        elif R < 60 and G < 60 and B < 60: val = '0'
        elif R == 254 and G == 254 and B == 254: val = 'F'
        elif R > 200 and G > 200 and B > 200: val = '1'
        else: val = '?'
        row.append(val)
    grid.append(row)

# Row-major index 82 (1-based): row = 81 // 14 = 5, col = 81 % 14 = 11
r_82 = 81 // 14
c_82 = 81 % 14
print(f"puzzle.png row-major cell 82 (row {r_82}, col {c_82}): color '{grid[r_82][c_82]}'")

# Spiral index 82 (1-based)
# Spiral CCW inwards from (0,0):
# (0,0) down to (13,0), right to (13,13), up to (0,13), left to (0,1)...
visited = [[False]*14 for _ in range(14)]
spiral_order = []
r, c = 0, 0
dr, dc = 1, 0 # start moving down (CCW)
for _ in range(196):
    spiral_order.append((r, c, grid[r][c]))
    visited[r][c] = True
    nr, nc = r + dr, c + dc
    if 0 <= nr < 14 and 0 <= nc < 14 and not visited[nr][nc]:
        r, c = nr, nc
    else:
        # turn CCW (down -> right -> up -> left -> down)
        if (dr, dc) == (1, 0): dr, dc = 0, 1
        elif (dr, dc) == (0, 1): dr, dc = -1, 0
        elif (dr, dc) == (-1, 0): dr, dc = 0, -1
        elif (dr, dc) == (0, -1): dr, dc = 1, 0
        r, c = r + dr, c + dc

cell_spiral_82 = spiral_order[81] # 0-based 81 is 82nd
print(f"puzzle.png spiral cell 82: coord ({cell_spiral_82[0]}, {cell_spiral_82[1]}), color '{cell_spiral_82[2]}'")

