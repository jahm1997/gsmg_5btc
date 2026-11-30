from PIL import Image
import numpy as np
from collections import Counter

im = Image.open('puzzles/gsmg_5btc/gsmg_repo/SalPhaselonCosmicDuality.png')
arr = np.array(im)
H, W, C = arr.shape
print(f"SalPhaselonCosmicDuality.png dimensions: {W} x {H}")

# Check colors
colors = Counter(tuple(p) for p in arr.reshape(-1, 3))
print(f"Total unique colors: {len(colors)}")
print("Most common colors:")
for c, n in colors.most_common(10):
    hex_c = '#{:02x}{:02x}{:02x}'.format(*c)
    print(f"  {c} = {hex_c}: {n} px ({n/(W*H):.1%})")

