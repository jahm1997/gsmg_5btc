from PIL import Image
from collections import Counter

img = Image.open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\puzzle.png")
w, h = img.size

# 1. Inspect QR code region: bbox=(9,1297)..(224,1512)
qr_colors = Counter()
for y in range(1290, 1525):
    for x in range(0, 235):
        rgb = img.getpixel((x, y))[:3]
        hx = "%02x%02x%02x" % rgb
        qr_colors[hx] += 1

print("=== Colores en la zona del QR Code (x=0..235, y=1290..1525) ===")
for hx, cnt in qr_colors.most_common():
    print(f"#{hx}: {cnt} px")

# Donde estan exactamente #fafafa y #fcfcfc en el QR code?
for target in ["fafafa", "fcfcfc"]:
    pts = []
    for y in range(1290, 1525):
        for x in range(0, 235):
            hx = "%02x%02x%02x" % img.getpixel((x, y))[:3]
            if hx == target:
                pts.append((x, y))
    xs = sorted(set(p[0] for p in pts))
    ys = sorted(set(p[1] for p in pts))
    print(f"\n#{target}: {len(pts)} px | min=({min(xs)},{min(ys)}) max=({max(xs)},{max(ys)})")
    print(f"  unique x ({len(xs)}): {xs[:20]} ...")
    print(f"  unique y ({len(ys)}): {ys[:20]} ...")

# 2. Inspect rows y = 1047..1068 (around the red line and just below it)
print("\n=== Filas alrededor de la linea roja (y=1046..1068) ===")
for y in range(1046, 1068):
    row_c = Counter("%02x%02x%02x" % img.getpixel((x, y))[:3] for x in range(w))
    print(f"y={y}: {dict(row_c)}")

# 3. Inspect bottom rows y = 1545..1555
print("\n=== Filas del borde inferior (y=1545..1555) ===")
for y in range(1545, 1556):
    row_c = Counter("%02x%02x%02x" % img.getpixel((x, y))[:3] for x in range(w))
    print(f"y={y}: {dict(row_c)}")

