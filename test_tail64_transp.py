tail_64 = "xcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga"
assert len(tail_64) == 64

# Reshape into 8 rows of 8 columns:
grid_8x8 = [tail_64[i*8:(i+1)*8] for i in range(8)]
print("8x8 Grid of tail_64:")
for r_idx, row in enumerate(grid_8x8):
    print(f"Row {r_idx}: {row}")

# Function for columnar transposition
def transpose_8x8(grid, perm):
    # perm is a permutation of 0..7
    # Read column by column in order of perm:
    cols = []
    for c in perm:
        col_str = "".join(grid[r][c] for r in range(8))
        cols.append(col_str)
    return "".join(cols)

keys_8 = [
    ("FUBCDORA", "FUBCDORA"),
    ("NGKYMVPS", "NGKYMVPS"),
    ("salapjgs", "salapjgs"),
    ("sorertci", "sorertci"),
]

for label, k in keys_8:
    indexed = sorted(enumerate(k.lower()), key=lambda x: (x[1], x[0]))
    perm = [idx for idx, _ in indexed]
    res_col = transpose_8x8(grid_8x8, perm)
    res_col_rev = transpose_8x8(grid_8x8, perm[::-1])
    print(f"\n--- Transposition by {label} (perm={perm}) ---")
    print(f"Col-by-col:     {res_col}")
    print(f"Col-by-col rev: {res_col_rev}")
