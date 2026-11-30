# Analisis de las 44 blancas y 35 negras vs la particion 44/47 de s0
import numpy as np

# We have the 14x14 board cells and colors
# Let's inspect test_exp668_transposed_reflection_14x14.py to get the exact color of every cell (r, c)
# In test_exp668, let's see how BOARD14 was loaded or defined.
with open("puzzles/gsmg_5btc/test_exp668_transposed_reflection_14x14.py", "r", encoding="utf-8") as f:
    lines = f.readlines()

for i, line in enumerate(lines):
    if "BOARD" in line or "COLOR" in line or "RAW_GRID" in line:
        print(f"Line {i}: {line.strip()[:100]}")
