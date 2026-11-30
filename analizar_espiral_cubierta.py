import numpy as np

def espiral_idx(N=14):
    idx = {}
    top, bottom, left, right = 0, N-1, 0, N-1
    k = 1
    while top <= bottom and left <= right:
        for i in range(top, bottom+1): idx[(i, left)] = k; k += 1
        left += 1
        for j in range(left, right+1): idx[(bottom, j)] = k; k += 1
        bottom -= 1
        if left <= right:
            for i in range(bottom, top-1, -1): idx[(i, right)] = k; k += 1
            right -= 1
        if top <= bottom:
            for j in range(right, left-1, -1): idx[(top, j)] = k; k += 1
            top += 1
    return idx

sp = espiral_idx(14)

covered_cells = []
for c in range(3, 11):
    covered_cells.append((6, c))
for c in range(3, 11):
    covered_cells.append((7, c))

print("=== 16 Celdas cubiertas por SYSTEM FAILURE ===")
for r, c in sorted(covered_cells, key=lambda x: sp[x]):
    print(f"Celda ({r:2d}, {c:2d}) -> Indice espiral: {sp[(r, c)]:3d}")

# Notice that the rabbit nest (the central 4 cells) are:
# (6,6) -> 193
# (7,6) -> 194
# (7,7) -> 195
# (6,7) -> 196
# THEY ARE THE FINAL 4 CELLS OF THE SPIRAL (193, 194, 195, 196)!
print("\nRabbit nest spiral indices:")
for r, c in [(6,6), (7,6), (7,7), (6,7)]:
    print(f"  ({r}, {c}) -> {sp[(r,c)]}")

