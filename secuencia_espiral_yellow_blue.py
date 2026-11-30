from PIL import Image

img = Image.open("puzzles/gsmg_5btc/gsmg_repo/puzzle.png").convert("RGB")
cell_w = 1047 / 14
cell_h = 1047 / 14

matrix_colors = []
for r in range(14):
    row = []
    for c in range(14):
        cx = int((c + 0.5) * cell_w)
        cy = int((r + 0.5) * cell_h)
        col = img.getpixel((cx, cy))
        if col[0] > 200 and col[1] > 200 and col[2] < 50:
            ctype = 'Y'
        elif col[0] < 100 and col[1] < 100 and col[2] > 150:
            ctype = 'B'
        elif col[0] < 50 and col[1] < 50 and col[2] < 50:
            ctype = 'K'
        else:
            ctype = 'W'
        row.append(ctype)
    matrix_colors.append(row)

# Phase 0 CCW Spiral coordinates for 14x14:
def spiral_ccw_14():
    coords = []
    top, bottom, left, right = 0, 13, 0, 13
    while top <= bottom and left <= right:
        # Down
        for r in range(top, bottom + 1):
            coords.append((r, left))
        left += 1
        # Right
        for c in range(left, right + 1):
            coords.append((bottom, c))
        bottom -= 1
        # Up
        if left <= right:
            for r in range(bottom, top - 1, -1):
                coords.append((r, right))
            right -= 1
        # Left
        if top <= bottom:
            for c in range(right, left - 1, -1):
                coords.append((top, c))
            top += 1
    return coords

spiral_path = spiral_ccw_14()
assert len(spiral_path) == 196

# Full sequence of 196 colors in spiral:
spiral_seq = [matrix_colors[r][c] for r, c in spiral_path]

# Filter only Yellow and Blue:
yb_spiral = [(i, spiral_seq[i]) for i in range(196) if spiral_seq[i] in ('Y', 'B')]

print(f"Total Y and B in spiral: {len(yb_spiral)}")
yb_string = "".join(col for i, col in yb_spiral)
print(f"Sequence of Y and B in CCW spiral: {yb_string}")

# Spiral indices of Y and B (0 to 195):
yb_indices = [i for i, col in yb_spiral]
print(f"Indices of Y and B in spiral (0-indexed): {yb_indices}")
# 1-indexed:
yb_indices_1 = [i + 1 for i, col in yb_spiral]
print(f"Indices of Y and B in spiral (1-indexed): {yb_indices_1}")

# Check which indices are prime numbers:
def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

primes_yb = [(idx, col) for idx, col in zip(yb_indices_1, yb_string) if is_prime(idx)]
print(f"\nPrimes among 1-indexed Y/B positions ({len(primes_yb)} primes):")
print(" ".join(f"{idx}:{col}" for idx, col in primes_yb))
print("String of prime colors:", "".join(col for idx, col in primes_yb))
print("String of prime numbers:", "".join(str(idx) for idx, col in primes_yb))

