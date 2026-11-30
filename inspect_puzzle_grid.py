import os
from PIL import Image
import numpy as np

img = Image.open('puzzles/gsmg_5btc/puzzle.png').convert('RGB')
arr = np.array(img)
H, W, _ = arr.shape
print(f"Image size: {W}x{H}")

cell_w = W / 14.0
print(f"Cell width: {cell_w} px")

# Check grid (top 1048x1048)
grid_colors = []
for r in range(14):
    row = []
    for c in range(14):
        cy = int((r + 0.5) * cell_w)
        cx = int((c + 0.5) * cell_w)
        rgb = tuple(int(x) for x in arr[cy, cx])
        row.append(rgb)
    grid_colors.append(row)

# Classify colors
cells_by_color = {'black': [], 'white': [], 'blue': [], 'yellow': [], 'fefefe': []}
for r in range(14):
    for c in range(14):
        rgb = grid_colors[r][c]
        R, G, B = rgb
        if (R, G, B) == (254, 254, 254):
            cells_by_color['fefefe'].append((r, c))
        elif R > 200 and G > 200 and B > 200:
            cells_by_color['white'].append((r, c))
        elif R < 50 and G < 50 and B < 50:
            cells_by_color['black'].append((r, c))
        elif B > 150 and R < 100:
            cells_by_color['blue'].append((r, c))
        elif R > 180 and G > 180 and B < 100:
            cells_by_color['yellow'].append((r, c))
        else:
            print(f"Unclassified at ({r}, {c}): {rgb}")

for k, v in cells_by_color.items():
    print(f"Color {k}: {len(v)} cells")

# Check distribution in Upper Triangle (c > r), Diagonal (c == r), Lower Triangle (c < r)
print("\n--- Distribution across Triangles ---")
for region_name, cond in [
    ("Upper (c > r) [91 cells]", lambda r, c: c > r),
    ("Diagonal (c == r) [14 cells]", lambda r, c: c == r),
    ("Lower (c < r) [91 cells]", lambda r, c: c < r),
]:
    count_blue = sum(1 for (r, c) in cells_by_color['blue'] if cond(r, c))
    count_yellow = sum(1 for (r, c) in cells_by_color['yellow'] if cond(r, c))
    count_black = sum(1 for (r, c) in cells_by_color['black'] if cond(r, c))
    count_white = sum(1 for (r, c) in cells_by_color['white'] if cond(r, c))
    count_fefefe = sum(1 for (r, c) in cells_by_color['fefefe'] if cond(r, c))
    total_region = count_blue + count_yellow + count_black + count_white + count_fefefe
    print(f"{region_name}: Total={total_region} | Blue={count_blue}, Yellow={count_yellow}, Black={count_black}, White={count_white}, FEFEFE={count_fefefe}")

# Check what is below the grid (y > 1048 px)
print(f"\n--- Below the 14x14 Grid (y: 1048 to {H}) ---")
lower_arr = arr[1048:, :]
print(f"Lower region size: {W} x {H - 1048}")
