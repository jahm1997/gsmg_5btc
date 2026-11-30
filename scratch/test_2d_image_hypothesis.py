import json
import math
import zlib
from pathlib import Path
from PIL import Image

BASE = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
OUT_DIR = Path(r"C:\Users\jahm1997\.gemini\antigravity\brain\d85acf32-169e-4930-941a-c1b477d64860\scratch")
OUT_DIR.mkdir(parents=True, exist_ok=True)

B = json.loads((BASE / "bloques_salphaseion.json").read_text())
dbbi = B["dbbi"]
faed = B["faed"]
abba1 = B["abba1"]
sopa_prefix = dbbi + abba1 + faed  # 91 + 104 + 570 = 765

# 1. Build a POSITIVE CONTROL: a 19x30 binary Yin-Yang image + the 14x14 Genesis grid
def make_yinyang_ctrl(h=19, w=30):
    arr = []
    cy, cx = (h - 1) / 2.0, (w - 1) / 2.0
    R = min(h, w) / 2.0 - 0.5
    for y in range(h):
        for x in range(w):
            dy = (y - cy)
            dx = (x - cx) * (h / w)
            r = math.hypot(dx, dy)
            if r > R:
                arr.append(0)
            else:
                val = 1 if dx >= 0 else 0
                if math.hypot(dx, dy + R/2) < R/2: val = 1
                if math.hypot(dx, dy - R/2) < R/2: val = 0
                if math.hypot(dx, dy + R/2) < R/6: val = 0
                if math.hypot(dx, dy - R/2) < R/6: val = 1
                arr.append(val)
    return arr

def spatial_2d_score(vals, w):
    """
    Measures 2D vertical neighbor correlation (pixel(r,c) vs pixel(r+1,c)),
    which is HIGH when width W matches the true image width!
    Returns z-score of vertical Pearson correlation.
    """
    n = len(vals)
    m = n - w
    if m < 15:
        return 0.0, 0.0
    mean = sum(vals) / n
    var = sum((x - mean) ** 2 for x in vals) / n
    if var < 1e-12:
        return 0.0, 0.0
    cov = sum((vals[i] - mean) * (vals[i + w] - mean) for i in range(m)) / m
    r = cov / var
    z = r * math.sqrt(m)
    return z, r

def binary_projections(s):
    """All natural ways to turn a..i into a numeric or binary image."""
    projs = {}
    projs["gray_1..9"] = [ord(c) - ord('a') + 1 for c in s]
    projs["parity_odd"] = [(ord(c) - ord('a') + 1) % 2 for c in s]
    projs["primes_bceg"] = [1 if c in "bceg" else 0 for c in s]
    projs["vowels_aei"] = [1 if c in "aei" else 0 for c in s]
    projs["ge_e"] = [1 if c >= 'e' else 0 for c in s]
    projs["ge_f"] = [1 if c >= 'f' else 0 for c in s]
    projs["ge_g"] = [1 if c >= 'g' else 0 for c in s]
    projs["only_g"] = [1 if c == 'g' else 0 for c in s]
    projs["only_gi"] = [1 if c in "gi" else 0 for c in s]
    projs["only_be"] = [1 if c in "be" else 0 for c in s]
    projs["only_b"] = [1 if c == 'b' else 0 for c in s]
    # Also 3-bit and 4-bit binary expansions of each digit!
    bits4 = []
    for c in s:
        v = ord(c) - ord('a') + 1
        bits4.extend([(v >> k) & 1 for k in (3, 2, 1, 0)])
    projs["bits4_1..9"] = bits4
    # Base-9 integer -> raw bitstream
    num9 = 0
    for c in s:
        num9 = num9 * 9 + (ord(c) - ord('a'))
    projs["base9_bits"] = [int(b) for b in bin(num9)[2:]]
    # Base-10 integer -> raw bitstream
    num10 = int("".join(str(ord(c) - ord('a') + 1) for c in s))
    projs["base10_bits"] = [int(b) for b in bin(num10)[2:]]
    return projs

# POSITIVE CONTROL: Yin-Yang 19x30
yy = make_yinyang_ctrl(19, 30)
print("=== CONTROL POSITIVO: IMAGEN YIN-YANG 19x30 (570 px) ===")
yy_scores = sorted([(spatial_2d_score(yy, w)[0], w) for w in range(5, 65)], reverse=True)
print("Top-5 anchuras detectadas en Yin-Yang 19x30:", [(w, f"z={z:+.2f}") for z, w in yy_scores[:5]])
assert yy_scores[0][1] == 30, "Control positivo falló!"
print("[PASS] El detector 2D clavó exactamente W=30 (z=+15+)!\n")

# SCAN FAED (570), DBBI (91), and SOPA_PREFIX (765)
def scan_2d(name, s, max_w=65):
    print(f"=== ESCANEO 2D DE COHERENCIA VERTICAL: {name} (len={len(s)}) ===")
    projs = binary_projections(s)
    global_top = []
    for pname, vals in projs.items():
        wmax = min(max_w, len(vals) // 4)
        best = sorted([(spatial_2d_score(vals, w)[0], w, spatial_2d_score(vals, w)[1]) for w in range(4, wmax + 1)], reverse=True)
        for z, w, r in best[:2]:
            global_top.append((z, pname, w, r, len(vals)))
    global_top.sort(reverse=True)
    for z, pname, w, r, nv in global_top[:12]:
        print(f"  z={z:+6.2f} (r={r:+.3f}) | W={w:2d} (H={nv/w:5.1f}) | {pname}")
    return global_top

top_faed = scan_2d("faed", faed, max_w=95)
print()
top_dbbi = scan_2d("dbbi", dbbi, max_w=30)
print()
top_pref = scan_2d("dbbi+abba1+faed", sopa_prefix, max_w=95)

# 2. Check for ANY binary file magic headers in raw byte conversions of faed / dbbi
print("\n=== CHEQUEO DE CABECERAS MÁGICAS DE IMAGEN/ARCHIVO EN FAED Y DBBI ===")
MAGICS = {
    b"\x89PNG": "PNG", b"GIF87a": "GIF87a", b"GIF89a": "GIF89a", b"\xff\xd8\xff": "JPEG",
    b"BM": "BMP", b"PK\x03\x04": "ZIP", b"\x1f\x8b": "GZIP", b"x\x9c": "ZLIB",
    b"<svg": "SVG", b"P1": "PBM_ASCII", b"P4": "PBM_BIN", b"P5": "PGM", b"P6": "PPM",
    b"RIFF": "RIFF/WEBP", b"%PDF": "PDF", b"ID3": "MP3",
}
for name, s in [("faed", faed), ("dbbi", dbbi)]:
    for base in (9, 10):
        for off in (0, 1):
            if base == 9 and off == 1: continue
            for rev in (False, True):
                src = s[::-1] if rev else s
                n = 0
                for c in src: n = n * base + (ord(c) - ord('a') + off)
                bs = n.to_bytes((n.bit_length() + 7) // 8, "big")
                for b_var, vlbl in [(bs, "BE"), (bs[::-1], "LE")]:
                    for mg, mname in MAGICS.items():
                        if b_var.startswith(mg):
                            print(f"  [MAGIC HIT!] {name} base={base} off={off} rev={rev} {vlbl} starts with {mname}!")
                        elif len(mg) >= 3 and mg in b_var:
                            print(f"  [SUB-MAGIC] {name} base={base} off={off} rev={rev} {vlbl} contains {mname} at {b_var.find(mg)}")
print("  (Done magic header scan)")

# 3. Render visual contact sheets (PNG) so we can inspect faed & dbbi directly with vision!
def render_grid_img(vals, w, scale=12, is_gray=False):
    h = math.ceil(len(vals) / w)
    img = Image.new("RGB", (w * scale, h * scale), (20, 20, 20))
    px = img.load()
    vmin, vmax = min(vals), max(vals)
    span = max(1, vmax - vmin)
    for idx, v in enumerate(vals):
        r, c = divmod(idx, w)
        if is_gray:
            g = int(255 * (v - vmin) / span)
            col = (g, g, g)
        else:
            col = (245, 245, 245) if v else (15, 20, 35)
        for dy in range(scale):
            for dx in range(scale):
                px[c * scale + dx, r * scale + dy] = col
    return img

# Contact sheet 1: FAED exact factorizations (30x19, 19x30, 38x15, 15x38, 57x10, 24x24) in grayscale + binary projections!
projs_f = binary_projections(faed)
panels = [
    ("faed gray W=30 (19x30)", projs_f["gray_1..9"], 30, True),
    ("faed only_g W=30", projs_f["only_g"], 30, False),
    ("faed only_gi W=30", projs_f["only_gi"], 30, False),
    ("faed ge_f W=30", projs_f["ge_f"], 30, False),
    ("faed gray W=19 (30x19)", projs_f["gray_1..9"], 19, True),
    ("faed gray W=38 (15x38)", projs_f["gray_1..9"], 38, True),
    ("faed only_gi W=38", projs_f["only_gi"], 38, False),
    ("faed gray W=24 (24x24)", projs_f["gray_1..9"], 24, True),
    ("faed only_gi W=24", projs_f["only_gi"], 24, False),
    ("faed gray W=15 (38x15)", projs_f["gray_1..9"], 15, True),
    ("faed gray W=14 (Genesis W)", projs_f["gray_1..9"], 14, True),
    ("faed base9_bits W=42", projs_f["base9_bits"], 42, False),
]
# Add top-2 detected 2D peaks from scan_2d
for z, pname, w, r, nv in top_faed[:4]:
    panels.append((f"PEAK {pname} W={w} z={z:.1f}", projs_f[pname], w, pname == "gray_1..9"))

# Assemble contact sheet 1 (4 columns x 4 rows)
cell_w, cell_h = 460, 320
sheet = Image.new("RGB", (cell_w * 4, cell_h * 4), (10, 14, 24))
for idx, (title, vals, w, is_g) in enumerate(panels[:16]):
    sc = max(4, min(12, (cell_w - 20) // w, (cell_h - 30) // math.ceil(len(vals) / w)))
    im = render_grid_img(vals, w, scale=sc, is_gray=is_g)
    rr, cc = divmod(idx, 4)
    ox = cc * cell_w + (cell_w - im.width) // 2
    oy = rr * cell_h + (cell_h - im.height) // 2
    sheet.paste(im, (ox, oy))
p_faed = OUT_DIR / "faed_2d_contact_sheet.png"
sheet.save(p_faed)
print(f"\nGuardada hoja visual FAED: {p_faed}")

# Contact sheet 2: DBBI (7x13, 13x7, 10x10, 14x7)
projs_d = binary_projections(dbbi)
d_panels = [
    ("dbbi gray W=13 (7x13)", projs_d["gray_1..9"], 13, True),
    ("dbbi only_b W=13", projs_d["only_b"], 13, False),
    ("dbbi only_be W=13", projs_d["only_be"], 13, False),
    ("dbbi primes W=13", projs_d["primes_bceg"], 13, False),
    ("dbbi gray W=7 (13x7)", projs_d["gray_1..9"], 7, True),
    ("dbbi only_b W=7", projs_d["only_b"], 7, False),
    ("dbbi only_be W=7", projs_d["only_be"], 7, False),
    ("dbbi base9_bits W=17", projs_d["base9_bits"], 17, False),
]
sheet_d = Image.new("RGB", (260 * 4, 260 * 2), (10, 14, 24))
for idx, (title, vals, w, is_g) in enumerate(d_panels):
    sc = max(8, min(18, 220 // max(w, math.ceil(len(vals) / w))))
    im = render_grid_img(vals, w, scale=sc, is_gray=is_g)
    rr, cc = divmod(idx, 4)
    ox = cc * 260 + (260 - im.width) // 2
    oy = rr * 260 + (260 - im.height) // 2
    sheet_d.paste(im, (ox, oy))
p_dbbi = OUT_DIR / "dbbi_2d_contact_sheet.png"
sheet_d.save(p_dbbi)
print(f"Guardada hoja visual DBBI: {p_dbbi}")
