import numpy as np
from PIL import Image

img = Image.open('puzzles/gsmg_5btc/puzzle.png').convert('RGB')
arr = np.array(img)

# Crop the colored region
crop_colored = img.crop((40, 1100, 1000, 1440))
crop_colored.save('puzzles/gsmg_5btc/bottom_colored_strip.png')
print("Saved bottom_colored_strip.png (960 x 340)")

# Let's inspect along X-axis: how many blocks/cards/objects are there?
# Saturation profile across columns
sub_arr = arr[1112:1426, 45:995]
sat = np.max(sub_arr, axis=2).astype(int) - np.min(sub_arr, axis=2).astype(int)
col_has_color = np.sum(sat > 40, axis=0)

# Print contiguous blocks of color
blocks = []
in_block = False
start_x = 0
for i, count in enumerate(col_has_color):
    if count > 20 and not in_block:
        in_block = True
        start_x = i
    elif count <= 20 and in_block:
        in_block = False
        blocks.append((start_x + 45, i + 45))
if in_block:
    blocks.append((start_x + 45, len(col_has_color) + 45))

print(f"Found {len(blocks)} distinct colored blocks along X axis:")
for idx, (x1, x2) in enumerate(blocks):
    width = x2 - x1
    block_crop = img.crop((x1, 1112, x2, 1426))
    block_crop.save(f'puzzles/gsmg_5btc/block_{idx+1}.png')
    # Analyze colors in this block
    b_arr = np.array(block_crop)
    dom_color = np.median(b_arr[np.max(b_arr, axis=2) - np.min(b_arr, axis=2) > 40], axis=0)
    print(f"  Block {idx+1}: X=[{x1}, {x2}] (width {width}px) -> Dominant RGB={tuple(dom_color.astype(int))}")
