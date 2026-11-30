import json
import math
import re
from pathlib import Path
from PIL import Image, ImageChops

BASE = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
OUT_DIR = Path(r"C:\Users\jahm1997\.gemini\antigravity\brain\d85acf32-169e-4930-941a-c1b477d64860\scratch")
OUT_DIR.mkdir(parents=True, exist_ok=True)

B = json.loads((BASE / "bloques_salphaseion.json").read_text())
dbbi = B["dbbi"]
faed = B["faed"]
abba1 = B["abba1"]

# Official Genesis 14x14 binary grid (verified pixel-exact from hj_content_matrix.js)
GENESIS_GRID = [
    [0,0,1,1,0,1,0,0,1,0,1,1,0,0],
    [1,1,1,1,0,0,1,1,1,0,1,0,1,1],
    [1,1,0,1,1,1,0,1,0,0,1,0,0,1],
    [0,1,1,0,1,0,0,0,0,1,1,1,0,1],
    [0,1,1,0,0,0,1,1,0,0,0,1,1,0],
    [1,0,0,1,1,0,0,0,1,0,0,0,1,1],
    [1,0,0,1,1,1,0,0,0,1,0,0,0,0],
    [1,1,1,0,0,0,0,0,0,0,1,0,0,0],
    [0,0,0,1,1,1,0,1,1,1,1,1,0,1],
    [1,1,1,1,1,1,0,0,1,1,0,0,0,1],
    [1,1,0,1,0,0,0,0,0,1,1,0,1,1],
    [1,1,1,1,0,0,1,0,1,0,1,1,0,0],
    [0,1,0,1,1,1,0,1,0,0,0,1,1,0],
    [0,1,1,0,1,1,0,1,1,0,1,0,1,1],
]
BLUE = {(0,5),(1,2),(1,10),(2,7),(3,4),(4,1),(6,3),(7,0),(8,5),(8,13),(9,2),(11,8),(12,1),(13,2),(13,10)}
YELLOW = {(0,13),(4,9),(5,6),(5,10),(6,11),(7,12),(9,6),(10,7),(12,9)}

# CCW inward spiral coordinates for 14x14
def get_ccw_spiral(n=14):
    res = []
    top, bot, left, right = 0, n-1, 0, n-1
    while left <= right and top <= bot:
        for r in range(top, bot+1): res.append((r, left))
        left += 1
        for c in range(left, right+1): res.append((bot, c))
        bot -= 1
        if left <= right:
            for r in range(bot, top-1, -1): res.append((r, right))
            right -= 1
        if top <= bot:
            for c in range(right, left-1, -1): res.append((top, c))
            top += 1
    return res

SPIRAL14 = get_ccw_spiral(14)

def coherence_2d(grid):
    """Combined horizontal + vertical neighbor agreement z-score for a 2D binary grid."""
    h, w = len(grid), len(grid[0])
    flat = [grid[r][c] for r in range(h) for c in range(w)]
    p = sum(flat) / len(flat)
    if p <= 0.01 or p >= 0.99:
        return 0.0
    exp_same = p*p + (1-p)*(1-p)
    same = 0
    tot = 0
    for r in range(h):
        for c in range(w):
            if c + 1 < w:
                same += (grid[r][c] == grid[r][c+1])
                tot += 1
            if r + 1 < h:
                same += (grid[r][c] == grid[r+1][c])
                tot += 1
    se = math.sqrt(exp_same * (1 - exp_same) / tot)
    return (same / tot - exp_same) / se

def render_bin_grid(grid, scale=14):
    h, w = len(grid), len(grid[0])
    img = Image.new("RGB", (w * scale, h * scale), (10, 14, 24))
    px = img.load()
    vmin = min(min(row) for row in grid)
    vmax = max(max(row) for row in grid)
    span = max(1, vmax - vmin)
    is_bin = (vmax <= 1 and vmin >= 0)
    for r in range(h):
        for c in range(w):
            v = grid[r][c]
            if is_bin:
                col = (245, 248, 255) if v else (15, 20, 35)
            else:
                g = int(255 * (v - vmin) / span)
                col = (g, g, g)
            for dy in range(scale):
                for dx in range(scale):
                    px[c * scale + dx, r * scale + dy] = col
    return img

def rot90(g):
    h, w = len(g), len(g[0])
    return [[g[h-1-r][c] for r in range(h)] for c in range(w)]

def flip_h(g): return [row[::-1] for row in g]
def flip_v(g): return g[::-1]
def transp(g): return [[g[r][c] for r in range(len(g))] for c in range(len(g[0]))]
def xor_g(a, b): return [[a[r][c] ^ b[r][c] for c in range(len(a[0]))] for r in range(len(a))]
def and_g(a, b): return [[a[r][c] & b[r][c] for c in range(len(a[0]))] for r in range(len(a))]
def or_g(a, b):  return [[a[r][c] | b[r][c] for c in range(len(a[0]))] for r in range(len(a))]

# ==============================================================================
# PART 1: GENESIS 14x14 SELF-OVERLAYS (rotations, flips, halves!)
# ==============================================================================
print("=== 1. SUPERPOSICIÓN DEL TABLERO GÉNESIS 14x14 CONSIGO MISMO (ROTACIONES, ESPEJOS, MITADES) ===")
G = GENESIS_GRID
G90 = rot90(G)
G180 = rot90(G90)
G270 = rot90(G180)
GFH = flip_h(G)
GFV = flip_v(G)
GTR = transp(G)
# Half-shifted (shift 7 rows, shift 7 cols)
GSH_R7 = G[7:] + G[:7]
GSH_C7 = [row[7:] + row[:7] for row in G]
# Fold halves onto each other (7x14 top vs bottom, 14x7 left vs right)
TOP7 = G[:7]
BOT7 = G[7:]
BOT7_FLIP = G[7:][::-1]
LEFT7 = [row[:7] for row in G]
RIGHT7 = [row[7:] for row in G]
RIGHT7_FLIP = [row[7:][::-1] for row in G]

self_overlays = [
    ("G_orig", G),
    ("G XOR G90", xor_g(G, G90)),
    ("G XOR G180", xor_g(G, G180)),
    ("G XOR G270", xor_g(G, G270)),
    ("G XOR FlipH", xor_g(G, GFH)),
    ("G XOR FlipV", xor_g(G, GFV)),
    ("G XOR Transp", xor_g(G, GTR)),
    ("G AND G180", and_g(G, G180)),
    ("G OR G180", or_g(G, G180)),
    ("G XOR ShiftR7", xor_g(G, GSH_R7)),
    ("G XOR ShiftC7", xor_g(G, GSH_C7)),
    ("Top7 XOR Bot7", xor_g(TOP7, BOT7)),
    ("Top7 XOR Bot7Flip", xor_g(TOP7, BOT7_FLIP)),
    ("Left7 XOR Right7", xor_g(LEFT7, RIGHT7)),
    ("Left7 XOR Right7Flip", xor_g(LEFT7, RIGHT7_FLIP)),
    ("Colored_only(B+Y)", [[1 if (r,c) in BLUE or (r,c) in YELLOW else 0 for c in range(14)] for r in range(14)]),
]
for name, gr in self_overlays:
    print(f"  {name:22s} ({len(gr):2d}x{len(gr[0]):2d}): 2D_coherence z = {coherence_2d(gr):+6.2f}")

# Render sheet 1 (4x4)
sh1 = Image.new("RGB", (240*4, 240*4), (8, 12, 20))
for i, (name, gr) in enumerate(self_overlays):
    sc = min(14, 200 // max(len(gr), len(gr[0])))
    im = render_bin_grid(gr, scale=sc)
    rr, cc = divmod(i, 4)
    sh1.paste(im, (cc*240 + (240-im.width)//2, rr*240 + (240-im.height)//2))
p1 = OUT_DIR / "overlay_genesis_self.png"
sh1.save(p1)
print(f"Guardado: {p1}")

# ==============================================================================
# PART 2: OVERLAYS DE DBBI, ABBA1 Y FAED (CAPAS 14x14) SOBRE GÉNESIS 14x14!
# ==============================================================================
print("\n=== 2. SUPERPOSICIÓN (XOR/AND) DE DBBI / ABBA1 / FAED (14x14) SOBRE GÉNESIS 14x14 ===")
def str_to_14x14(s, bin_fn, spiral=False):
    bits = [bin_fn(ch) for ch in s]
    while len(bits) < 196:
        bits.append(0)
    g = [[0]*14 for _ in range(14)]
    if spiral:
        for i, (r, c) in enumerate(SPIRAL14):
            g[r][c] = bits[i]
    else:
        for i in range(196):
            g[i // 14][i % 14] = bits[i]
    return g

bin_fns = {
    "ge_e": lambda c: 1 if c >= 'e' else 0,
    "ge_f": lambda c: 1 if c >= 'f' else 0,
    "odd":  lambda c: (ord(c) - ord('a') + 1) % 2,
    "only_g": lambda c: 1 if c == 'g' else 0,
    "only_gi": lambda c: 1 if c in "gi" else 0,
    "only_b": lambda c: 1 if c == 'b' else 0,
    "only_be": lambda c: 1 if c in "be" else 0,
    "primes": lambda c: 1 if c in "bceg" else 0,
}

# Build 196-char sources:
# - dbbi (91) + abba1 (104) + 'a' (1) = 196!
# - dbbi (91) + 'a' + abba1 (104) = 196!
# - faed[0:196], faed[196:392], faed[374:570] (3 layers of 14x14!)
# - faed_layer1 XOR faed_layer2 XOR faed_layer3!
sources_196 = {
    "dbbi+abba1": dbbi + abba1 + "a",
    "abba1+dbbi": abba1 + dbbi + "a",
    "faed_0..196": faed[0:196],
    "faed_196..392": faed[196:392],
    "faed_374..570": faed[374:570],
    "faed_rev_0..196": faed[::-1][0:196],
}

overlay_scores = []
for sname, s196 in sources_196.items():
    for fname, fn in bin_fns.items():
        for sp in (False, True):
            M = str_to_14x14(s196, fn, spiral=sp)
            for opname, res in [("XOR", xor_g(G, M)), ("AND", and_g(G, M)), ("OR", or_g(G, M))]:
                z = coherence_2d(res)
                overlay_scores.append((z, f"{sname}|{fname}|sp={sp}|{opname}", res))

# Also 3-layer XOR of faed onto itself (layer0 XOR layer1, layer0 XOR layer1 XOR layer2)
for fname, fn in bin_fns.items():
    L0 = str_to_14x14(faed[0:196], fn, False)
    L1 = str_to_14x14(faed[196:392], fn, False)
    L2 = str_to_14x14(faed[374:570], fn, False)
    for lbl, gr in [
        (f"faed L0^L1 ({fname})", xor_g(L0, L1)),
        (f"faed L0^L1^L2 ({fname})", xor_g(xor_g(L0, L1), L2)),
        (f"faed L0^L1^L2^G ({fname})", xor_g(xor_g(xor_g(L0, L1), L2), G)),
    ]:
        overlay_scores.append((coherence_2d(gr), lbl, gr))

overlay_scores.sort(key=lambda x: x[0], reverse=True)
print("Top-12 superposiciones 14x14 por coherencia espacial 2D:")
for z, lbl, _ in overlay_scores[:12]:
    print(f"  z={z:+6.2f} | {lbl}")

# Render top-12 + 4 key canonical ones (4x4 sheet)
sh2 = Image.new("RGB", (240*4, 240*4), (8, 12, 20))
top16 = overlay_scores[:16]
for i, (z, lbl, gr) in enumerate(top16):
    im = render_bin_grid(gr, scale=14)
    rr, cc = divmod(i, 4)
    sh2.paste(im, (cc*240 + (240-im.width)//2, rr*240 + (240-im.height)//2))
p2 = OUT_DIR / "overlay_blocks_on_genesis.png"
sh2.save(p2)
print(f"Guardado: {p2}")

# ==============================================================================
# PART 3: REJILLAS ESTRICTAMENTE MULTIPLICADAS POR 14 (W=14 Y H=14, FILAS Y COLS!)
# ==============================================================================
print("\n=== 3. REJILLAS W=14 Y H=14 DE FAED (41x14 Y 14x41) Y DBBI (7x14 Y 14x7) ===")
def make_grid_w14(s, fn, col_major=False):
    w = 14
    h = math.ceil(len(s) / w)
    g = [[0]*w for _ in range(h)]
    for i, ch in enumerate(s):
        if col_major:
            c, r = divmod(i, h)
            if c < w and r < h: g[r][c] = fn(ch)
        else:
            r, c = divmod(i, w)
            g[r][c] = fn(ch)
    return g

def make_grid_h14(s, fn, col_major=False):
    h = 14
    w = math.ceil(len(s) / h)
    g = [[0]*w for _ in range(h)]
    for i, ch in enumerate(s):
        if col_major:
            c, r = divmod(i, h)
            g[r][c] = fn(ch)
        else:
            r, c = divmod(i, w)
            g[r][c] = fn(ch)
    return g

gray_fn = lambda c: ord(c) - ord('a') + 1
panels_14 = [
    ("faed H=14 row gray", make_grid_h14(faed, gray_fn, False)),
    ("faed H=14 col gray", make_grid_h14(faed, gray_fn, True)),
    ("faed H=14 row only_g", make_grid_h14(faed, bin_fns["only_g"], False)),
    ("faed H=14 col only_g", make_grid_h14(faed, bin_fns["only_g"], True)),
    ("faed H=14 row only_gi", make_grid_h14(faed, bin_fns["only_gi"], False)),
    ("faed H=14 col only_gi", make_grid_h14(faed, bin_fns["only_gi"], True)),
    ("faed H=14 row ge_f", make_grid_h14(faed, bin_fns["ge_f"], False)),
    ("faed H=14 col ge_f", make_grid_h14(faed, bin_fns["ge_f"], True)),
    ("faed W=14 row gray", make_grid_w14(faed, gray_fn, False)),
    ("faed W=14 row only_gi", make_grid_w14(faed, bin_fns["only_gi"], False)),
    ("faed W=14 row primes", make_grid_w14(faed, bin_fns["primes"], False)),
    ("faed W=14 row odd", make_grid_w14(faed, bin_fns["odd"], False)),
    ("dbbi W=14 row gray", make_grid_w14(dbbi, gray_fn, False)),
    ("dbbi W=14 row only_b", make_grid_w14(dbbi, bin_fns["only_b"], False)),
    ("dbbi H=14 col gray", make_grid_h14(dbbi, gray_fn, True)),
    ("dbbi H=14 col only_be", make_grid_h14(dbbi, bin_fns["only_be"], True)),
]
for lbl, gr in panels_14:
    if max(max(r) for r in gr) <= 1:
        print(f"  {lbl:24s} ({len(gr):2d}x{len(gr[0]):2d}): 2D_coherence z = {coherence_2d(gr):+6.2f}")

sh3 = Image.new("RGB", (440*4, 340*4), (8, 12, 20))
for i, (lbl, gr) in enumerate(panels_14):
    sc = max(5, min(14, 410 // len(gr[0]), 310 // len(gr)))
    im = render_bin_grid(gr, scale=sc)
    rr, cc = divmod(i, 4)
    sh3.paste(im, (cc*440 + (440-im.width)//2, rr*340 + (340-im.height)//2))
p3 = OUT_DIR / "grids_multiple_of_14.png"
sh3.save(p3)
print(f"Guardado: {p3}")
