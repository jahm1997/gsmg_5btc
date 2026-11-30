# Spiral traversal to get the exact index (0..195) of each cell in 14x14 grid
# Counter-Clockwise (CCW) inward spiral starting from top-left (0,0) going down!
# Let's check how the spiral was defined in the puzzle

def generate_ccw_spiral(N=14):
    grid = [[-1]*N for _ in range(N)]
    r, c = 0, 0
    dr, dc = 1, 0 # start moving down (CCW)
    for i in range(N * N):
        grid[r][c] = i
        nr, nc = r + dr, c + dc
        if 0 <= nr < N and 0 <= nc < N and grid[nr][nc] == -1:
            r, c = nr, nc
        else:
            # turn counter-clockwise: (1,0) -> (0,1) -> (-1,0) -> (0,-1)
            # wait: from down (1,0) turning CCW is right (0,1)!
            # from right (0,1) turning CCW is up (-1,0)!
            # from up (-1,0) turning CCW is left (0,-1)!
            # from left (0,-1) turning CCW is down (1,0)!
            if (dr, dc) == (1, 0):
                dr, dc = 0, 1
            elif (dr, dc) == (0, 1):
                dr, dc = -1, 0
            elif (dr, dc) == (-1, 0):
                dr, dc = 0, -1
            elif (dr, dc) == (0, -1):
                dr, dc = 1, 0
            r, c = r + dr, c + dc
    return grid

spiral_grid = generate_ccw_spiral(14)

yellow_coords = [
    (0, 13), (4, 9), (5, 6), (5, 10), (6, 11), (7, 12), (9, 6), (10, 7), (12, 9)
]

seed = "gsmg.io/theseedisplanted"

print("Yellow cells in CCW spiral:")
for r, c in yellow_coords:
    idx = spiral_grid[r][c]
    byte_idx = idx // 8
    bit_idx = idx % 8
    char = seed[byte_idx] if byte_idx < len(seed) else '?'
    print(f"Cell ({r:02d}, {c:02d}): Spiral_idx={idx:03d} -> Byte={byte_idx:02d} (Bit {bit_idx}) Char='{char}'")

# Let's check the diagonal ray in front of rabbit: (4,9), (5,10), (6,11), (7,12)
ray = [(4, 9), (5, 10), (6, 11), (7, 12)]
ray_chars = "".join(seed[spiral_grid[r][c] // 8] for r, c in ray)
print("\nRay in front of rabbit chars:", ray_chars)

