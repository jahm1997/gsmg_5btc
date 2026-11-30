from PIL import Image
from collections import Counter

img = Image.open(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\puzzle.png")

# QR bbox is x = 1..231 (231 px = 33 * 7), y = 1289..1519 (231 px = 33 * 7)
# Let's check each 7x7 module (mr=0..32, mc=0..32)
non_pure_modules = []
qr_matrix = []
for mr in range(33):
    row_bits = []
    for mc in range(33):
        x0 = 1 + mc * 7
        y0 = 1289 + mr * 7
        c = Counter()
        for dy in range(7):
            for dx in range(7):
                hx = "%02x%02x%02x" % img.getpixel((x0 + dx, y0 + dy))[:3]
                c[hx] += 1
        # Determine dominant color (black vs white)
        top_hx, top_cnt = c.most_common(1)[0]
        bit = 1 if int(top_hx[:2], 16) < 128 else 0
        row_bits.append(bit)
        if len(c) > 1 or top_hx not in ("000000", "ffffff"):
            non_pure_modules.append((mr, mc, dict(c)))
    qr_matrix.append(row_bits)

print(f"Total 7x7 modules in QR: {33*33} = 1089")
print(f"Modules with non-pure (#000000 / #ffffff) pixels: {len(non_pure_modules)}")
for mr, mc, cd in non_pure_modules[:40]:
    print(f"  module ({mr:2d},{mc:2d}) at px ({1+mc*7},{1289+mr*7}): {cd}")

# Also check if all 49 pixels of a 7x7 module are identical or if only borders of modules have #fafafa / #0f0f0f
# Let's inspect one module with #fafafa in detail
if non_pure_modules:
    mr0, mc0, _ = non_pure_modules[0]
    print(f"\nDetalle pixel a pixel del modulo ({mr0},{mc0}):")
    for dy in range(7):
        line = ["%02x%02x%02x" % img.getpixel((1 + mc0*7 + dx, 1289 + mr0*7 + dy))[:3] for dx in range(7)]
        print(" ", " ".join(line))

