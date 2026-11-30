def generate_ccw_spiral(N=14):
    grid = [[-1]*N for _ in range(N)]
    r, c = 0, 0
    dr, dc = 1, 0
    for i in range(N * N):
        grid[r][c] = i
        nr, nc = r + dr, c + dc
        if 0 <= nr < N and 0 <= nc < N and grid[nr][nc] == -1:
            r, c = nr, nc
        else:
            if (dr, dc) == (1, 0): dr, dc = 0, 1
            elif (dr, dc) == (0, 1): dr, dc = -1, 0
            elif (dr, dc) == (-1, 0): dr, dc = 0, -1
            elif (dr, dc) == (0, -1): dr, dc = 1, 0
            r, c = r + dr, c + dc
    return grid

spiral_grid = generate_ccw_spiral(14)
seed = "gsmg.io/theseedisplanted"

blue_coords = [
    (0, 5), (1, 2), (1, 10), (2, 7), (3, 4), (4, 1), (6, 3), (7, 0),
    (8, 5), (8, 13), (9, 2), (11, 8), (12, 1), (13, 2), (13, 10)
]

blue_chars = []
for r, c in blue_coords:
    idx = spiral_grid[r][c]
    b = idx // 8
    char = seed[b]
    blue_chars.append((idx, b, char, (r, c)))

blue_chars.sort(key=lambda x: x[0])
for idx, b, char, rc in blue_chars:
    print(f"Spiral_idx={idx:03d} Byte={b:02d} Char='{char}' at {rc}")

blue_word = "".join(x[2] for x in blue_chars)
print("\nBlue word in spiral order (15 chars):", blue_word)

