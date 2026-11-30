import numpy as np

# Original 14x14 grid
grid = np.array([
    [0,0,1,1,0,1,0,0,1,0,1,1,0,0],
    [1,1,1,1,0,0,1,1,1,0,1,0,1,1],
    [1,1,0,1,1,1,0,1,0,0,1,0,0,1],
    [0,1,1,0,1,0,0,0,0,1,1,1,0,1],
    [0,1,1,0,0,0,1,1,0,0,0,1,1,0],
    [1,0,0,1,1,0,0,0,1,0,0,0,1,1],
    [1,0,0,1,1,1,0,0,0,1,0,0,0,0],
    [1,1,1,0,0,0,0,0,0,0,1,0,0,0],
    [0,0,0,1,1,1,0,1,1,1,1,1,0,1],
    [1,1,1,1,1,1,0,0,1,1,0,0,0,1],
    [1,1,0,1,0,0,0,0,0,1,1,0,1,1],
    [1,1,1,1,0,0,1,0,1,0,1,1,0,0],
    [0,1,0,1,1,1,0,1,0,0,0,1,1,0],
    [0,1,1,0,1,1,0,1,1,0,1,0,1,1]
])

dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"

# CCW Spiral coordinates from matrix.js
spiral_coords = [
    [0,0],[1,0],[2,0],[3,0],[4,0],[5,0],[6,0],[7,0],[8,0],[9,0],[10,0],[11,0],[12,0],[13,0],
    [13,1],[13,2],[13,3],[13,4],[13,5],[13,6],[13,7],[13,8],[13,9],[13,10],[13,11],[13,12],[13,13],
    [12,13],[11,13],[10,13],[9,13],[8,13],[7,13],[6,13],[5,13],[4,13],[3,13],[2,13],[1,13],[0,13],
    [0,12],[0,11],[0,10],[0,9],[0,8],[0,7],[0,6],[0,5],[0,4],[0,3],[0,2],[0,1],
    [1,1],[2,1],[3,1],[4,1],[5,1],[6,1],[7,1],[8,1],[9,1],[10,1],[11,1],[12,1],
    [12,2],[12,3],[12,4],[12,5],[12,6],[12,7],[12,8],[12,9],[12,10],[12,11],[12,12],
    [11,12],[10,12],[9,12],[8,12],[7,12],[6,12],[5,12],[4,12],[3,12],[2,12],[1,12],
    [1,11],[1,10],[1,9],[1,8],[1,7],[1,6],[1,5],[1,4],[1,3],[1,2],
    [2,2],[3,2],[4,2],[5,2],[6,2],[7,2],[8,2],[9,2],[10,2],[11,2],
    [11,3],[11,4],[11,5],[11,6],[11,7],[11,8],[11,9],[11,10],[11,11],
    [10,11],[9,11],[8,11],[7,11],[6,11],[5,11],[4,11],[3,11],[2,11],
    [2,10],[2,9],[2,8],[2,7],[2,6],[2,5],[2,4],[2,3],
    [3,3],[4,3],[5,3],[6,3],[7,3],[8,3],[9,3],[10,3],
    [10,4],[10,5],[10,6],[10,7],[10,8],[10,9],[10,10],
    [9,10],[8,10],[7,10],[6,10],[5,10],[4,10],[3,10],
    [3,9],[3,8],[3,7],[3,6],[3,5],[3,4],
    [4,4],[5,4],[6,4],[7,4],[8,4],[9,4],
    [9,5],[9,6],[9,7],[9,8],[9,9],
    [8,9],[7,9],[6,9],[5,9],[4,9],
    [4,8],[4,7],[4,6],[4,5],
    [5,5],[6,5],[7,5],[8,5],
    [8,6],[8,7],[8,8],
    [7,8],[6,8],[5,8],
    [5,7],[5,6],
    [6,6],[7,6],
    [7,7],
    [6,7]
]

def decode_spiral(g):
    bits = [g[r, c] for r, c in spiral_coords]
    byts = [int("".join(map(str, bits[i:i+8])), 2) for i in range(0, 192, 8)]
    try:
        return bytes(byts).decode("ascii")
    except:
        return bytes(byts).hex()

print("Original spiral text:", decode_spiral(grid))

# Bit conversions for dbbi
bit_options = {
    "primes_bceg": [1 if c in "bceg" else 0 for c in dbbi],
    "parity_odd": [(ord(c) - ord('a') + 1) % 2 for c in dbbi],
    "letter_b": [1 if c == 'b' else 0 for c in dbbi],
    "b_or_e": [1 if c in "be" else 0 for c in dbbi],
}

# Test replacing upper triangle or lower triangle
for opt_name, dbbi_bits in bit_options.items():
    # 1. Replace Upper Triangle
    g_up = grid.copy()
    idx = 0
    for r in range(14):
        for c in range(r + 1, 14):
            g_up[r, c] = dbbi_bits[idx]
            idx += 1
    res_up = decode_spiral(g_up)
    
    # 2. Replace Lower Triangle
    g_low = grid.copy()
    idx = 0
    for r in range(14):
        for c in range(0, r):
            g_low[r, c] = dbbi_bits[idx]
            idx += 1
    res_low = decode_spiral(g_low)
    
    # 3. XOR with Upper Triangle
    g_xor_up = grid.copy()
    idx = 0
    for r in range(14):
        for c in range(r + 1, 14):
            g_xor_up[r, c] ^= dbbi_bits[idx]
            idx += 1
    res_xor_up = decode_spiral(g_xor_up)
    
    # 4. XOR with Lower Triangle
    g_xor_low = grid.copy()
    idx = 0
    for r in range(14):
        for c in range(0, r):
            g_xor_low[r, c] ^= dbbi_bits[idx]
            idx += 1
    res_xor_low = decode_spiral(g_xor_low)
    
    print(f"\n--- Bit mode: {opt_name} ---")
    print(f"Replace Upper Spiral: {res_up}")
    print(f"Replace Lower Spiral: {res_low}")
    print(f"XOR Upper Spiral:     {res_xor_up}")
    print(f"XOR Lower Spiral:     {res_xor_low}")

