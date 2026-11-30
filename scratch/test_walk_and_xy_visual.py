import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

BASE = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
OUT_DIR = Path(r"C:\Users\jahm1997\.gemini\antigravity\brain\d85acf32-169e-4930-941a-c1b477d64860\scratch")
B = json.loads((BASE / "bloques_salphaseion.json").read_text())
dbbi = B["dbbi"]
faed = B["faed"]

# Different natural 8-direction + stay/pen mappings for a..i (1..9)
# 1) Numpad layout:
#    7 8 9    (g h i)
#    4 5 6    (d e f)
#    1 2 3    (a b c)
DIR_NUMPAD = {
    'a': (-1,  1), 'b': ( 0,  1), 'c': ( 1,  1),
    'd': (-1,  0), 'e': ( 0,  0), 'f': ( 1,  0),
    'g': (-1, -1), 'h': ( 0, -1), 'i': ( 1, -1),
}
# 2) Top-down keypad (phone):
#    1 2 3    (a b c)
#    4 5 6    (d e f)
#    7 8 9    (g h i)
DIR_PHONE = {
    'a': (-1, -1), 'b': ( 0, -1), 'c': ( 1, -1),
    'd': (-1,  0), 'e': ( 0,  0), 'f': ( 1,  0),
    'g': (-1,  1), 'h': ( 0,  1), 'i': ( 1,  1),
}
# 3) Clockwise 8 dirs (a..h) + i=stay/lift
DIR_CW = {
    'a': (0, -1), 'b': (1, -1), 'c': (1, 0), 'd': (1, 1),
    'e': (0, 1),  'f': (-1, 1), 'g': (-1, 0), 'h': (-1, -1), 'i': (0, 0),
}
# 4) Pen-up/down: what if 'g' (most frequent in faed) or 'e' (center) is STEP FORWARD / PEN, or a=0..h=7 dirs + i=pen?
# Also test pairs (x, y) on 9x9 grid (both faed and dbbi)

def render_walk(s, dmap, size=320, pen_toggle=None):
    pts = [(0, 0)]
    x, y = 0, 0
    pen = True
    segs = []
    for ch in s:
        if pen_toggle and ch == pen_toggle:
            pen = not pen
            continue
        dx, dy = dmap[ch]
        nx, ny = x + dx, y + dy
        if pen and (dx != 0 or dy != 0):
            segs.append(((x, y), (nx, ny)))
        x, y = nx, ny
        pts.append((x, y))
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    minx, maxx = min(xs), max(xs)
    miny, maxy = min(ys), max(ys)
    span = max(1, maxx - minx, maxy - miny)
    pad = 20
    sc = (size - 2 * pad) / span
    img = Image.new("RGB", (size, size), (12, 16, 26))
    dr = ImageDraw.Draw(img)
    nseg = max(1, len(segs))
    for idx, ((x1, y1), (x2, y2)) in enumerate(segs):
        # Color gradient from cyan to amber to see temporal flow
        t = idx / nseg
        col = (int(50 + 205 * t), int(220 - 80 * t), int(255 - 200 * t))
        p1 = (pad + (x1 - minx) * sc, pad + (y1 - miny) * sc)
        p2 = (pad + (x2 - minx) * sc, pad + (y2 - miny) * sc)
        dr.line([p1, p2], fill=col, width=2)
    return img

def render_xy_pairs(s, size=320, connected=False):
    img = Image.new("RGB", (size, size), (12, 16, 26))
    dr = ImageDraw.Draw(img)
    pad = 30
    step = (size - 2 * pad) / 8.0
    pts = []
    counts = {}
    for i in range(0, len(s) - 1, 2):
        x = ord(s[i]) - ord('a')
        y = ord(s[i+1]) - ord('a')
        counts[(x, y)] = counts.get((x, y), 0) + 1
        pts.append((pad + x * step, pad + y * step))
    if connected:
        for i in range(len(pts) - 1):
            t = i / max(1, len(pts) - 1)
            col = (int(50 + 205 * t), int(220 - 80 * t), int(255 - 200 * t))
            dr.line([pts[i], pts[i+1]], fill=col, width=1)
    else:
        maxc = max(counts.values())
        for (x, y), c in counts.items():
            g = int(40 + 215 * c / maxc)
            cx, cy = pad + x * step, pad + y * step
            r = step * 0.42
            dr.rectangle([cx - r, cy - r, cx + r, cy + r], fill=(g, g, int(g * 0.9)))
    return img

# Assemble 3x2 sheet for FAED + 3x2 sheet for DBBI
panels = [
    render_walk(faed, DIR_NUMPAD),
    render_walk(faed, DIR_PHONE),
    render_walk(faed, DIR_CW),
    render_xy_pairs(faed, connected=False),
    render_walk(dbbi, DIR_NUMPAD),
    render_walk(dbbi, DIR_PHONE),
    render_walk(dbbi, DIR_CW),
    render_xy_pairs(dbbi, connected=False),
]
sheet = Image.new("RGB", (320 * 4, 320 * 2), (5, 8, 14))
for idx, im in enumerate(panels):
    r, c = divmod(idx, 4)
    sheet.paste(im, (c * 320, r * 320))
out_path = OUT_DIR / "walk_and_xy_sheet.png"
sheet.save(out_path)
print(f"Guardado: {out_path}")
