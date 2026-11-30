from PIL import Image

img = Image.open('puzzles/gsmg_5btc/puzzle.png').convert('RGB')
visited = [[False]*14 for _ in range(14)]
r, c = 0, 0
dr, dc = 1, 0
spiral = []
for step in range(196):
    pixel = img.getpixel((c * 75 + 37, r * 75 + 37))
    spiral.append((step, r, c, pixel))
    visited[r][c] = True
    nr, nc = r + dr, c + dc
    if not (0 <= nr < 14 and 0 <= nc < 14 and not visited[nr][nc]):
        if dr == 1 and dc == 0: dr, dc = 0, 1
        elif dr == 0 and dc == 1: dr, dc = -1, 0
        elif dr == -1 and dc == 0: dr, dc = 0, -1
        elif dr == 0 and dc == -1: dr, dc = 1, 0
        nr, nc = r + dr, c + dc
    r, c = nr, nc

for step, r, c, px in spiral:
    if px == (254, 254, 254) or px[0] != px[1] or step in [104, 163, 164]:
        print(f"Step {step:3d} (1-based: {step+1:3d}): row {r:2d}, col {c:2d} | color #{px[0]:02x}{px[1]:02x}{px[2]:02x}")

