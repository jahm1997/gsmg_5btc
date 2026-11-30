import os
from PIL import Image
import numpy as np

img = Image.open('puzzles/gsmg_5btc/puzzle.png')
W, H = img.size
lower = img.crop((0, 1048, W, H))

# Save lower region as artifact / inspection image
lower_path = 'puzzles/gsmg_5btc/lower_region_inspection.png'
lower.save(lower_path)
print(f"Saved lower region ({lower.size}) to {lower_path}")

# Let's inspect colors and features in lower region
arr = np.array(lower.convert('RGB'))
print("Lower region shape:", arr.shape)

# Let's find unique colors or non-black/non-white features
unique_colors = len(np.unique(arr.reshape(-1, 3), axis=0))
print("Unique colors in lower region:", unique_colors)

# Check QR code location and size
# Check text location
# Check rabbit location
