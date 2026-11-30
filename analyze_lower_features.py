import numpy as np
from PIL import Image

img = Image.open('puzzles/gsmg_5btc/lower_region_inspection.png').convert('RGB')
arr = np.array(img)
H, W, _ = arr.shape
print(f"Lower region: {W} x {H}")

# Check where non-white and non-black pixels are located
# Thresholding: background is usually white (255, 255, 255) or dark
# Let's find distinct bounding boxes of content
# A pixel is foreground if it's not pure white (e.g. max(R,G,B) < 250 or variance > 10)
mask = ~((arr[:, :, 0] > 250) & (arr[:, :, 1] > 250) & (arr[:, :, 2] > 250))
print(f"Foreground pixels: {np.sum(mask)} / {W*H} ({np.sum(mask)/(W*H)*100:.1f}%)")

# Let's find horizontal slices with content
row_counts = np.sum(mask, axis=1)
active_rows = np.where(row_counts > 0)[0]
if len(active_rows) > 0:
    print(f"Active Y range: {active_rows[0]} to {active_rows[-1]}")

col_counts = np.sum(mask, axis=0)
active_cols = np.where(col_counts > 0)[0]
if len(active_cols) > 0:
    print(f"Active X range: {active_cols[0]} to {active_cols[-1]}")

# Let's sample colors in the lower region
unique_colors, counts = np.unique(arr.reshape(-1, 3), axis=0, return_counts=True)
sorted_indices = np.argsort(-counts)
print("\nTop 10 most frequent colors:")
for i in range(min(10, len(unique_colors))):
    idx = sorted_indices[i]
    c = unique_colors[idx]
    print(f"  RGB {tuple(c)}: {counts[idx]} pixels ({counts[idx]/(W*H)*100:.2f}%)")
