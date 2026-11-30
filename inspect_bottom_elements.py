import numpy as np
from PIL import Image

img = Image.open('puzzles/gsmg_5btc/puzzle.png').convert('RGB')
arr = np.array(img)
H, W, _ = arr.shape

bottom_arr = arr[1062:, :]
b_H, b_W, _ = bottom_arr.shape
print(f"Bottom section below red bar: {b_W} x {b_H}")

# Crop and save the bottom section
bottom_img = img.crop((0, 1062, W, H))
bottom_img.save('puzzles/gsmg_5btc/bottom_section.png')
print("Saved bottom section to puzzles/gsmg_5btc/bottom_section.png")

# Let's find distinct elements by horizontal slices
# Non-background pixels (background is ~245, 245, 245)
bg = np.array([245, 245, 245])
diff = np.abs(bottom_arr.astype(int) - bg)
dist = np.sum(diff, axis=2)
non_bg = dist > 30

col_presence = np.sum(non_bg, axis=0)
active_cols = np.where(col_presence > 10)[0]

# Detect columns of separate elements
# Divide horizontally: left, center, right
print(f"Non-bg pixels in bottom section: {np.sum(non_bg)}")

# Let's inspect sub-regions:
# Left third (X: 0 to 350)
left_crop = img.crop((0, 1062, 350, H))
left_crop.save('puzzles/gsmg_5btc/bottom_left.png')

# Center third (X: 350 to 700)
center_crop = img.crop((350, 1062, 700, H))
center_crop.save('puzzles/gsmg_5btc/bottom_center.png')

# Right third (X: 700 to 1048)
right_crop = img.crop((700, 1062, W, H))
right_crop.save('puzzles/gsmg_5btc/bottom_right.png')

print("Saved bottom_left.png, bottom_center.png, bottom_right.png")
