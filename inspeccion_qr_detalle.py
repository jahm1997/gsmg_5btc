from PIL import Image
from collections import Counter

img = Image.open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\puzzle.png")
w, h = img.size

# 1. Inspect y=1065 and y=1066 where 171 pixels are #ffffff
for y in [1065, 1066]:
    white_xs = [x for x in range(w) if "%02x%02x%02x" % img.getpixel((x, y))[:3] == "ffffff"]
    print(f"y={y}: {len(white_xs)} white px | range: {min(white_xs)}..{max(white_xs)}")

# 2. Check all columns x = 1040..1047 across the whole image
print("\n=== Columnas del borde derecho (x=1043..1047) ===")
for x in range(1043, 1048):
    col_c = Counter("%02x%02x%02x" % img.getpixel((x, y))[:3] for y in range(h))
    print(f"x={x}: {dict(col_c)}")

# 3. Check QR code structure and dimensions
# Find bounding box of black pixels (#000000) in QR area (x=0..250, y=1280..1530)
black_pts = [(x, y) for y in range(1280, 1530) for x in range(0, 250)
             if "%02x%02x%02x" % img.getpixel((x, y))[:3] == "000000"]
minx = min(p[0] for p in black_pts)
maxx = max(p[0] for p in black_pts)
miny = min(p[1] for p in black_pts)
maxy = max(p[1] for p in black_pts)
print(f"\nQR black bbox: ({minx},{miny})..({maxx},{maxy}) | width={maxx-minx+1}, height={maxy-miny+1}")

# Measure module size in top-left finder pattern of QR code
row_min = ["1" if img.getpixel((x, miny))[:3][0] < 128 else "0" for x in range(minx, maxx+1)]
print("Primera fila del QR:", "".join(row_min[:80]))

