from PIL import Image

img = Image.open("puzzles/gsmg_5btc/gsmg_repo/puzzle.png").convert("RGB")
cell_w = 1047 / 14
cell_h = 1047 / 14

matrix_colors = []
for r in range(14):
    row = []
    for c in range(14):
        # sample center of each cell
        cx = int((c + 0.5) * cell_w)
        cy = int((r + 0.5) * cell_h)
        col = img.getpixel((cx, cy))
        
        # Classify color:
        # Yellow: (255, 242, 0)
        # Blue: (63, 72, 204)
        # Black: (0, 0, 0)
        # White: (255, 255, 255) or (254, 254, 254)
        if col[0] > 200 and col[1] > 200 and col[2] < 50:
            ctype = 'Y' # Yellow
        elif col[0] < 100 and col[1] < 100 and col[2] > 150:
            ctype = 'B' # Blue
        elif col[0] < 50 and col[1] < 50 and col[2] < 50:
            ctype = 'K' # Black
        else:
            ctype = 'W' # White
        row.append(ctype)
    matrix_colors.append(row)

print("=== MATRIZ 14x14 DE COLORES ===")
for r in range(14):
    print(" ".join(matrix_colors[r]))

y_count = sum(row.count('Y') for row in matrix_colors)
b_count = sum(row.count('B') for row in matrix_colors)
k_count = sum(row.count('K') for row in matrix_colors)
w_count = sum(row.count('W') for row in matrix_colors)

print(f"\nConteos:")
print(f"  Yellow (Y): {y_count}")
print(f"  Blue   (B): {b_count}")
print(f"  Black  (K): {k_count}")
print(f"  White  (W): {w_count}")
print(f"  Total Yellow + Blue: {y_count + b_count}")

