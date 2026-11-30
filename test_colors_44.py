# Check correlation between the 44 white cells and the 44 middle characters
from PIL import Image
import numpy as np

# Load puzzle.png board
img = Image.open("puzzles/gsmg_5btc/graphic_salphaseion.png")
# We also have the colors from the board in previous scripts
# Let's inspect test_exp668_transposed_reflection_14x14.py for the exact colors of the 14x14 grid
with open("puzzles/gsmg_5btc/test_exp668_transposed_reflection_14x14.py", "r", encoding="utf-8") as f:
    code = f.read()

# Let's see how colors are defined in test_exp668 or test_exp670
print("Found colors in test_exp668?", "WHITE" in code or "BLANCO" in code)
