import string

tail_64 = "xcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga"
assert len(tail_64) == 64

# Convert to 8x8 grid
grid = [[tail_64[r*8 + c] for c in range(8)] for r in range(8)]

# 1. CCW Spiral (Genesis style: down, right, up, left, inward)
def spiral_ccw(g):
    matrix = [row[:] for row in g]
    out = []
    while matrix and matrix[0]:
        # 1. Down left column
        for r in range(len(matrix)):
            out.append(matrix[r][0])
        matrix = [row[1:] for row in matrix]
        if not matrix or not matrix[0]: break
        
        # 2. Right bottom row
        for c in range(len(matrix[-1])):
            out.append(matrix[-1][c])
        matrix = matrix[:-1]
        if not matrix or not matrix[0]: break
        
        # 3. Up right column
        for r in range(len(matrix)-1, -1, -1):
            out.append(matrix[r][-1])
        matrix = [row[:-1] for row in matrix]
        if not matrix or not matrix[0]: break
        
        # 4. Left top row
        for c in range(len(matrix[0])-1, -1, -1):
            out.append(matrix[0][c])
        matrix = matrix[1:]
    return "".join(out)

# 2. CW Spiral (standard: right, down, left, up, inward)
def spiral_cw(g):
    matrix = [row[:] for row in g]
    out = []
    while matrix and matrix[0]:
        # Right top
        out.extend(matrix[0])
        matrix = matrix[1:]
        if not matrix or not matrix[0]: break
        # Down right
        for r in range(len(matrix)):
            out.append(matrix[r][-1])
        matrix = [row[:-1] for row in matrix]
        if not matrix or not matrix[0]: break
        # Left bottom
        out.extend(matrix[-1][::-1])
        matrix = matrix[:-1]
        if not matrix or not matrix[0]: break
        # Up left
        for r in range(len(matrix)-1, -1, -1):
            out.append(matrix[r][0])
        matrix = [row[1:] for row in matrix]
    return "".join(out)

# 3. Boustrophedon
def boustrophedon(g):
    out = []
    for r_idx, row in enumerate(g):
        if r_idx % 2 == 0:
            out.extend(row)
        else:
            out.extend(row[::-1])
    return "".join(out)

# 4. Column Boustrophedon
def boustrophedon_col(g):
    out = []
    for c_idx in range(8):
        col = [g[r][c_idx] for r in range(8)]
        if c_idx % 2 == 0:
            out.extend(col)
        else:
            out.extend(col[::-1])
    return "".join(out)

# 5. Transpose (Cols)
cols_str = "".join(''.join(grid[r][c] for r in range(8)) for c in range(8))

s_ccw = spiral_ccw(grid)
s_cw = spiral_cw(grid)
boust_row = boustrophedon(grid)
boust_c = boustrophedon_col(grid)

print("=== RE-INDEXING EXPERIMENTS ON TAIL_64 (8x8) ===")
print(f"Original (Rows):       {tail_64}")
print(f"Transposed (Cols):     {cols_str}")
print(f"Genesis CCW Spiral:    {s_ccw}")
print(f"Standard CW Spiral:   {s_cw}")
print(f"Boustrophedon (Rows): {boust_row}")
print(f"Boustrophedon (Cols): {boust_c}")

# Check for words in these reindexed streams
all_streams = [
    ("Original", tail_64),
    ("Cols", cols_str),
    ("CCW Spiral", s_ccw),
    ("CW Spiral", s_cw),
    ("Boust Rows", boust_row),
    ("Boust Cols", boust_c),
    ("CCW Rev", s_ccw[::-1]),
    ("CW Rev", s_cw[::-1]),
]

keywords_test = [
    "desk", "jrk", "smg", "gsmg", "you", "won", "vic", "cam", "nut", "dud", "uwer",
    "yin", "yang", "half", "lucy", "key", "btc", "door", "seed", "ado", "rab", "bit"
]

print("\n=== PALABRAS DETECTADAS EN LOS RE-INDEXADOS ===")
for label, s in all_streams:
    found = [w for w in keywords_test if w in s]
    print(f"{label:18s}: {found}")
