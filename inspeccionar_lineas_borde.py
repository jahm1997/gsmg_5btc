from PIL import Image
import numpy as np

img = Image.open("puzzles/gsmg_5btc/gsmg_repo/puzzle.png").convert("RGB")
arr = np.array(img)

print("Checking left edge (x=0..15, y=0..1047):")
# Let's see what unique colors exist in the first 10 pixels of x across all 14 rows:
cell_h = 1047 / 14
for r in range(14):
    y_start = int(r * cell_h)
    y_end = int((r + 1) * cell_h)
    edge_strip = arr[y_start:y_end, 0:10]
    # Check if there is non-black/white pattern
    mean_color = edge_strip.mean(axis=(0,1))
    print(f"Row {r:2d} (y={y_start:4d}..{y_end:4d}): mean RGB={mean_color.astype(int)}")

print("\nChecking horizontal grid lines between rows:")
for r in range(1, 14):
    y = int(r * cell_h)
    line = arr[y-1:y+2, 0:1047]
    print(f"Grid line {r:2d} at y={y}: mean RGB={line.mean(axis=(0,1)).astype(int)}")

