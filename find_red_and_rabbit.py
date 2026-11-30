import numpy as np
from PIL import Image

img = Image.open('puzzles/gsmg_5btc/puzzle.png').convert('RGB')
arr = np.array(img)
H, W, _ = arr.shape

# Find all pixels matching red (237, 28, 36)
red_mask = (arr[:, :, 0] == 237) & (arr[:, :, 1] == 28) & (arr[:, :, 2] == 36)
y_indices, x_indices = np.where(red_mask)
print(f"Red pixels count: {len(y_indices)}")
if len(y_indices) > 0:
    min_y, max_y = np.min(y_indices), np.max(y_indices)
    min_x, max_x = np.min(x_indices), np.max(x_indices)
    print(f"Red bounding box: Y=[{min_y}, {max_y}] (height {max_y - min_y + 1}), X=[{min_x}, {max_x}] (width {max_x - min_x + 1})")

# Let's crop around the red region and save it
if len(y_indices) > 0:
    crop_red = img.crop((max(0, min_x - 10), max(0, min_y - 10), min(W, max_x + 10), min(H, max_y + 10)))
    crop_red.save('puzzles/gsmg_5btc/red_feature.png')
    print("Saved red feature to puzzles/gsmg_5btc/red_feature.png")

# Now let's check what features exist in the lower 508 pixels:
# Where is the QR code?
# Where is the rabbit?
# Where is the text?
