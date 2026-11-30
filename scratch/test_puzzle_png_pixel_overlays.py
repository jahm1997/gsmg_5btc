from pathlib import Path
from PIL import Image, ImageChops

BASE = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
OUT_DIR = Path(r"C:\Users\jahm1997\.gemini\antigravity\brain\d85acf32-169e-4930-941a-c1b477d64860\scratch")

im = Image.open(BASE / "puzzle.png").convert("RGB")
print("puzzle.png size:", im.size)

# Board area is y=0..1047, x=0..1047 (14x14 grid!)
board = im.crop((0, 0, min(im.width, 1047), min(im.height, 1047)))
print("board crop size:", board.size)

# Build pixel-level overlays on the official puzzle.png board:
# 1. Board DIFF Board rotated 180 (Yin-Yang symmetry!)
# 2. Board DIFF Board rotated 90
# 3. Board DIFF Board flipped Left-Right (mirror!)
# 4. Board DIFF Board flipped Top-Bottom
# 5. Board XOR Board flipped Left-Right (true bitwise XOR!)
# 6. Board XOR Board rotated 180
# 7. Left half over Right half (DIFF & XOR)
# 8. Top half over Bottom half (DIFF & XOR)

def xor_rgb(a, b):
    # PIL logical xor per channel
    a1, a2, a3 = a.split()
    b1, b2, b3 = b.split()
    def xch(c1, c2):
        return Image.eval(ImageChops.difference(c1, c2), lambda v: v)
    # Exact bitwise XOR via raw bytes
    ba, bb = a.tobytes(), b.tobytes()
    bx = bytes(x ^ y for x, y in zip(ba, bb))
    return Image.frombytes("RGB", a.size, bx)

w, h = board.size
# Resize to 420x420 (exact multiple of 14: 30 px per cell!) for clean visual inspection
b420 = board.resize((420, 420), Image.NEAREST)
b90  = b420.transpose(Image.ROTATE_90)
b180 = b420.transpose(Image.ROTATE_180)
b270 = b420.transpose(Image.ROTATE_270)
bflr = b420.transpose(Image.FLIP_LEFT_RIGHT)
bftb = b420.transpose(Image.FLIP_TOP_BOTTOM)

# Halves: left 210x420 over right 210x420 (direct and mirrored), top 420x210 over bottom 420x210
lh = b420.crop((0, 0, 210, 420))
rh = b420.crop((210, 0, 420, 420))
th = b420.crop((0, 0, 420, 210))
bh = b420.crop((0, 210, 420, 420))

panels = [
    b420,
    xor_rgb(b420, b180),
    xor_rgb(b420, bflr),
    xor_rgb(b420, bftb),
    xor_rgb(b420, b90),
    ImageChops.multiply(b420, b180),
    ImageChops.difference(lh, rh.transpose(Image.FLIP_LEFT_RIGHT)),
    ImageChops.difference(th, bh.transpose(Image.FLIP_TOP_BOTTOM)),
]

sheet = Image.new("RGB", (440 * 4, 440 * 2), (10, 14, 24))
for i, p in enumerate(panels):
    r, c = divmod(i, 4)
    ox = c * 440 + (440 - p.width) // 2
    oy = r * 440 + (440 - p.height) // 2
    sheet.paste(p, (ox, oy))

out = OUT_DIR / "puzzle_png_pixel_overlays.png"
sheet.save(out)
print(f"Guardado: {out}")
