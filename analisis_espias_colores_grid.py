# Compare positions of Yellow (9) and Blue (15) with finalGrid from HTML
grid_lines = [
    "00110100101100",
    "11110011101011",
    "11011101001001",
    "01101000011101",
    "01100011000110",
    "10011000100011",
    "10011100010000",
    "11100000001000",
    "00011101111101",
    "11111100110001",
    "11010000011011",
    "11110010101100",
    "01011101000110",
    "01101101101011"
]

# From clasificar_puzzle_img.py
yellow_coords = [
    (0, 13), (4, 9), (5, 6), (5, 10), (6, 11), (7, 12), (9, 6), (10, 7), (12, 9)
]

blue_coords = [
    (0, 5), (1, 2), (1, 10), (2, 7), (3, 4), (4, 1), (6, 3), (7, 0),
    (8, 5), (8, 13), (9, 2), (11, 8), (12, 1), (13, 2), (13, 10)
]

print(f"Total Yellow: {len(yellow_coords)}")
print(f"Total Blue: {len(blue_coords)}")

# What are the bits in finalGrid at Yellow coordinates?
yellow_bits = "".join(grid_lines[r][c] for r, c in yellow_coords)
print("Bits in finalGrid at Yellow coords:", yellow_bits)

# What are the bits in finalGrid at Blue coordinates?
blue_bits = "".join(grid_lines[r][c] for r, c in blue_coords)
print("Bits in finalGrid at Blue coords:", blue_bits)

all_color_bits = "".join(grid_lines[r][c] for r, c in yellow_coords + blue_coords)
print("All 24 color bits (Yellow + Blue):", all_color_bits)

# Also in reading order (row by row, 0..13)
sorted_coords = sorted(yellow_coords + blue_coords, key=lambda rc: (rc[0], rc[1]))
reading_order_bits = "".join(grid_lines[r][c] for r, c in sorted_coords)
reading_order_types = "".join('Y' if (r,c) in yellow_coords else 'B' for r,c in sorted_coords)
print("\nIn reading order (24 cells):")
print("Types:", reading_order_types)
print("Bits :", reading_order_bits)

# Let's map to gsmg.io/theseedisplanted (24 chars)
seed = "gsmg.io/theseedisplanted"
mapped_chars = "".join(seed[i] for i, b in enumerate(reading_order_bits) if b == '1')
print("Seed chars where bit==1:", mapped_chars)
mapped_chars_0 = "".join(seed[i] for i, b in enumerate(reading_order_bits) if b == '0')
print("Seed chars where bit==0:", mapped_chars_0)

