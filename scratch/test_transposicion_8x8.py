import json

with open('bloques_salphaseion.json', 'r', encoding='utf-8') as f:
    soup_data = json.load(f)

faed = soup_data['faed']
tokens_faed = []
idx = 0
while idx < len(faed):
    c = faed[idx]
    if c in ('g', 'i') and idx + 1 < len(faed):
        tokens_faed.append(c + faed[idx+1])
        idx += 2
    else:
        tokens_faed.append(c)
        idx += 1

s3a = tokens_faed[306:370]
s3b = tokens_faed[372:436]

# Convert s3a and s3b into 8x8 grids of tokens
grid_3a = [s3a[r*8:(r+1)*8] for r in range(8)]
grid_3b = [s3b[r*8:(r+1)*8] for r in range(8)]

tail_64 = "xcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga"

# What are the column ranks of row 0 of tail_64: 'xcpkwgbn'?
# sorted('xcpkwgbn') -> 'b', 'c', 'g', 'k', 'n', 'p', 'w', 'x'
row0 = tail_64[:8]
col_order = sorted(range(8), key=lambda i: row0[i])
print(f"Key row 0: {row0} -> Col order: {col_order}")

# Transpose columns of grid_3a and grid_3b by col_order
def transpose_cols(grid, order):
    out = []
    for r in grid:
        out.append([r[i] for i in order])
    return out

t_3a = transpose_cols(grid_3a, col_order)
t_3b = transpose_cols(grid_3b, col_order)

print("\n--- Transposed 3a (by cols) ---")
for r in t_3a:
    print(" ".join(r))

print("\n--- Transposed 3b (by cols) ---")
for r in t_3b:
    print(" ".join(r))
