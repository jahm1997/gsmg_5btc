# Exact color of all 91 cells in Upper Triangle of 14x14 board
from PIL import Image
import numpy as np

# We have the 14x14 board from puzzle.png
img = Image.open("puzzles/gsmg_5btc/graphic_salphaseion.png")
# Let's inspect test_exp669 or test_exp672 where board was loaded
with open("puzzles/gsmg_5btc/test_exp672_hydrogen_algebra_dbbi_m91.py", "r", encoding="utf-8") as f:
    text = f.read()

# Search for 44 white cells in test_exp672
for line in text.splitlines():
    if "44" in line or "35" in line:
        print(line)
