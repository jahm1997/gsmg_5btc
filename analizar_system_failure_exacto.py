import numpy as np

# 14x14 grid
grid = [
    [0, 0, 1, 1, 0, 1, 0, 0, 1, 0, 1, 1, 0, 0],
    [1, 1, 1, 1, 0, 0, 1, 1, 1, 0, 1, 0, 1, 1],
    [1, 1, 0, 1, 1, 1, 0, 1, 0, 0, 1, 0, 0, 1],
    [0, 1, 1, 0, 1, 0, 0, 0, 0, 1, 1, 1, 0, 1],
    [0, 1, 1, 0, 0, 0, 1, 1, 0, 0, 0, 1, 1, 0],
    [1, 0, 0, 1, 1, 0, 0, 0, 1, 0, 0, 0, 1, 1],
    [1, 0, 0, 1, 1, 1, 0, 0, 0, 1, 0, 0, 0, 0], # Row 6 (0-indexed)
    [1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0], # Row 7 (0-indexed)
    [0, 0, 0, 1, 1, 1, 0, 1, 1, 1, 1, 1, 0, 1],
    [1, 1, 1, 1, 1, 1, 0, 0, 1, 1, 0, 0, 0, 1],
    [1, 1, 0, 1, 0, 0, 0, 0, 0, 1, 1, 0, 1, 1],
    [1, 1, 1, 1, 0, 0, 1, 0, 1, 0, 1, 1, 0, 0],
    [0, 1, 0, 1, 1, 1, 0, 1, 0, 0, 0, 1, 1, 0],
    [0, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 1]
]

# Looking at Image 4:
# Row 6 shows on left: [1, 0, 0] (cols 0, 1, 2)
# Row 6 shows on right: [0, 0, 0] (cols 11, 12, 13)
# Row 7 shows on left: [1, 1, 1] (cols 0, 1, 2)
# Row 7 shows on right: [0, 0, 0] (cols 11, 12, 13)

# Covered columns are cols 3, 4, 5, 6, 7, 8, 9, 10 (8 columns) in rows 6 and 7
covered_r6 = grid[6][3:11]
covered_r7 = grid[7][3:11]

print("Covered in Row 6 (cols 3..10):", covered_r6)
print("Covered in Row 7 (cols 3..10):", covered_r7)

b6_str = "".join(str(x) for x in covered_r6)
b7_str = "".join(str(x) for x in covered_r7)
b16_str = b6_str + b7_str
print(f"Row 6 covered bits: {b6_str} -> hex: {hex(int(b6_str, 2))} -> int: {int(b6_str, 2)}")
print(f"Row 7 covered bits: {b7_str} -> hex: {hex(int(b7_str, 2))} -> int: {int(b7_str, 2)}")
print(f"Total 16 covered bits: {b16_str} -> hex: {hex(int(b16_str, 2))} -> int: {int(b16_str, 2)}")

# What about the central 4 cells (the rabbit nest: 6,6; 7,6; 7,7; 6,7)?
# In grid:
# grid[6][6] = 0
# grid[7][6] = 0
# grid[7][7] = 0
# grid[6][7] = 0
print("\nRabbit nest 4 cells in grid:")
print(f"  (6,6) = {grid[6][6]}, (7,6) = {grid[7][6]}, (7,7) = {grid[7][7]}, (6,7) = {grid[6][7]}")

# What if we examine the CSS positioning of .system-failure?
# Let's inspect CSS for .system-failure in gsmg_home.html

