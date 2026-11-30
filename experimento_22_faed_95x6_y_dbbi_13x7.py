"""
Experimento 22: Mapeo Exacto 570 = 6 x 95 (las 95 celdas '0' = 86 Blancas + 9 Amarillas del tablero 14x14) y 91 = 7 x 13
========================================================================================================================
Hecho estructural:
- En el tablero 14x14 hay exactamente 101 celdas '1' (86 negras + 15 azules) y 95 celdas '0' (86 blancas + 9 amarillas).
- El bloque 'faed' tiene exactamente 570 letras = 6 * 95 (o 95 bloques de 6 letras, o 6 planos de 95 letras!).
  Notese ademas que '#FEFEFE' tiene 6 caracteres hexadecimales y su pista dice 'fefefe is 101 010' (6 bits!).
- Al asignar los 95 grupos de 6 letras de 'faed' a las 95 celdas '0' (en orden Row-major, Col-major, Espiral Phase 0
  y Espiral Ulam desde el conejo (7,6)):
  1) ¿Que grupo de 6 letras cae exactamente sobre la celda #FEFEFE (7,4)?
  2) ¿Que 9 grupos de 6 letras (54 letras) caen sobre las 9 celdas AMARILLAS (o sobre las 4 amarillas primas de Ulam)?
  3) ¿Que 86 grupos de 6 letras (516 letras) caen sobre las 86 celdas BLANCAS (el lado Yang del Yin-Yang)?
  4) Si 'fefefe is 101 010' es una mascara de 6 bits (tomar las posiciones 1, 3, 5 de cada grupo de 6 letras, y hacer
     'zero-out' de las posiciones 2, 4, 6!), cada grupo de 6 letras se reduce a 3 letras (570 -> 285 letras)!

Ademas, para 'dbbi' (91 letras = 7 * 13):
- Si eliminamos la fila y columna de #FEFEFE (7,4), queda un tablero 13x13 (o 7x13), donde cada una de las 13 columnas
  tiene 7 letras (13 letras tiene 'matrixsumlist'!).
"""
import base64
import hashlib
import numpy as np
from pathlib import Path
from PIL import Image
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = Path(__file__).resolve().parent

SOUP_RAW = (
    "d b b i b f b h c c b e g b i h a b e b e i h b e g g e g e b e b b g e h h e b h h f b a b f d h b e f f c d b b f c c c g b f b e e g g e c b e d c i b f b f f g i g b e e e a b e "
    "a b b a b b a b a b b a a a a b a b b b a b a a a b b b a a b a a b b a b a a b a b b b b a a a a b b b a a b b a b b b a b a b a b b a b b a b a b b a b b a a a b b a b a a b a b b b a a b b a b b b a b a a "
    "f a e d g g e e d f c b d a b h h g g c a d c f e d d g f d g b g i g a a e d g g i a f a e c g h g g c d a i h e h a h b a h i g c e i f g b f g e f g a i f a b i f a g a e g e a c g b b e a g f g g e e g g a f b a c g f c d b e i f f a a f c i d a h g d e e f g h h c g g a e g d e b h h e g e g h c e g a d f b d i a g e f c i c g g i f d c g a a g g f b i g a i c f b h e c a e c b c e i a i c e b g b g i e c d e g g f g e g a e d g g f i i c i i i f i f h g g c g f g d c d g g e f c b e e i g e f i b g i b g g g h h f b c g i f d e h e d f d a g i c d b h i c g a i e d a e h a h g h h c i h d g h f h b i i c e c b i i c h i h i i i g i d d g e h h d f d c h c b a f g f b h a h e a g e g e c a f e h g c f g g g g c a g f h h g h b a i h i d i e h h f d e g g d g c i h g g g g g h a d a h i g i g b g e c g e d f c d g g a c c d e h i i c i g f b f f h g g a e i d b b e i b b e i i f d g f d h i e e e i e e e c i f d g d a h d i g g f h e g f i a f f i g g b c b c e h c e a b f b e d b i i b f b f d e d e e h g i g f a a i g g a g b e i i c h i e d i f b e h g b c c a h h b i i b i b b i b d c b a h a i d h f a h i i h i c"
).replace(" ", "")

DBBI = SOUP_RAW[:91]
FAED = SOUP_RAW[91+104:]

img = Image.open(BASE_DIR / "gsmg_repo" / "puzzle.png").convert("RGB")
arr = np.array(img)[:1047, :1048]
ch, cw = 1047 / 14.0, 1048 / 14.0

grid = [["" for _ in range(14)] for _ in range(14)]
for r in range(14):
    for c in range(14):
        sub = arr[int(r*ch)+5:int((r+1)*ch)-5, int(c*cw)+5:int((c*cw + cw))-5]
        sr, sg, sb = sub[...,0].astype(int), sub[...,1].astype(int), sub[...,2].astype(int)
        if ((sr == 254) & (sg == 254) & (sb == 254)).sum() > 100:
            grid[r][c] = "F"
        elif ((sr > 30) & (sr < 100) & (sg > 40) & (sg < 110) & (sb > 160)).sum() > 1500:
            grid[r][c] = "B"
        elif ((sr > 200) & (sg > 200) & (sb < 100)).sum() > 1500:
            grid[r][c] = "Y"
        elif ((sr < 30) & (sg < 30) & (sb < 30)).mean() > 0.5:
            grid[r][c] = "K"
        else:
            grid[r][c] = "W"

def ccw_spiral(n=14):
    vis = [[False]*n for _ in range(n)]
    dirs = [(1, 0), (0, 1), (-1, 0), (0, -1)]
    r = c = d = 0
    out = []
    for _ in range(n*n):
        out.append((r, c))
        vis[r][c] = True
        nr, nc = r + dirs[d][0], c + dirs[d][1]
        if not (0 <= nr < n and 0 <= nc < n and not vis[nr][nc]):
            d = (d + 1) % 4
            nr, nc = r + dirs[d][0], c + dirs[d][1]
        r, c = nr, nc
    return out

def ulam_ccw(rows=14, cols=14, cr=7, cc=6):
    pos = [(cr, cc)]
    dirs = [(0,1),(-1,0),(0,-1),(1,0)]
    step=1; r,c=cr,cc
    while len(pos)<rows*cols:
        for di in range(4):
            dr,dc=dirs[di]
            for _ in range(step):
                r+=dr; c+=dc
                if 0<=r<rows and 0<=c<cols: pos.append((r,c))
            if di%2==1: step+=1
    return pos

col_coords = [(r, c) for c in range(14) for r in range(14)]
row_coords = [(r, c) for r in range(14) for c in range(14)]
p0_coords  = ccw_spiral(14)
ul_coords  = ulam_ccw(14, 14, 7, 6)

# 95 bloques de 6 letras de FAED (y 6 planos de 95 letras)
chunks95_6 = [FAED[i*6:(i+1)*6] for i in range(95)]
planes6_95 = [FAED[i::6] for i in range(6)]  # stride 6

print("=== INSPECCION VISUAL DE 570 = 6 x 95 (95 CELDAS CERO = 85 W + 1 F + 9 Y) ===")
seeds = {}
def add_seed(lbl: str, b: bytes):
    if b and lbl not in seeds:
        seeds[lbl] = b

trans_1_9 = str.maketrans("abcdefghio", "1234567890")
trans_0_8 = str.maketrans("abcdefghi", "012345678")

def register_str_variants(prefix: str, s: str):
    if not s:
        return
    add_seed(f"{prefix}_str", s.encode())
    s19 = s.translate(trans_1_9)
    add_seed(f"{prefix}_d19", s19.encode())
    if s19.strip("0"):
        v = int(s19)
        hx = hex(v)[2:]
        if len(hx) % 2: hx = "0" + hx
        add_seed(f"{prefix}_int_raw", bytes.fromhex(hx))
        add_seed(f"{prefix}_int_hex", hx.encode())
    # Si solo tiene a..i: base 9
    if all(c in "abcdefghi" for c in s):
        s08 = s.translate(trans_0_8)
        add_seed(f"{prefix}_d08", s08.encode())
        v9 = int(s08, 9)
        hx9 = hex(v9)[2:]
        if len(hx9) % 2: hx9 = "0" + hx9
        add_seed(f"{prefix}_b9_raw", bytes.fromhex(hx9))
        add_seed(f"{prefix}_b9_hex", hx9.encode())

for tname, coords in [("row", row_coords), ("col", col_coords), ("p0", p0_coords), ("ulam", ul_coords)]:
    zero_cells = [(r, c) for r, c in coords if grid[r][c] in ("W", "F", "Y")]
    assert len(zero_cells) == 95, f"Esperadas 95 celdas 0, obtenidas {len(zero_cells)}"
    idx_f = zero_cells.index((7, 4))
    idx_y = [i for i, (r, c) in enumerate(zero_cells) if grid[r][c] == "Y"]
    idx_w = [i for i, (r, c) in enumerate(zero_cells) if grid[r][c] in ("W", "F")]
    idx_w85 = [i for i, (r, c) in enumerate(zero_cells) if grid[r][c] == "W"]

    f_chunk6 = chunks95_6[idx_f]
    f_plane6 = "".join(p[idx_f] for p in planes6_95)
    y_chunks = "".join(chunks95_6[i] for i in idx_y)
    w_chunks = "".join(chunks95_6[i] for i in idx_w)
    w85_chunks = "".join(chunks95_6[i] for i in idx_w85)

    print(f"[{tname:4s}] #FEFEFE (7,4) es la celda '0' #{idx_f+1:2d}/95 (0-based {idx_f:2d}) -> "
          f"chunk6='{f_chunk6}' (digits={f_chunk6.translate(trans_1_9)}), stride6='{f_plane6}'")
    print(f"       9 Amarillas indices (0-based): {idx_y} -> primeros 18 chars='{y_chunks[:18]}...'")

    register_str_variants(f"faed95_{tname}_F_chunk6", f_chunk6)
    register_str_variants(f"faed95_{tname}_F_plane6", f_plane6)
    register_str_variants(f"faed95_{tname}_Y9_54", y_chunks)
    register_str_variants(f"faed95_{tname}_W86_516", w_chunks)
    register_str_variants(f"faed95_{tname}_W85_510", w85_chunks)

    # Zero-out del chunk de #FEFEFE (reemplazar las 6 letras de #FEFEFE por 'oooooo' = '000000')
    faed_zF = "".join("oooooo" if i == idx_f else chunks95_6[i] for i in range(95))
    register_str_variants(f"faed95_{tname}_zeroF", faed_zF)
    # Zero-out de las 9 celdas amarillas en faed (deja las 86 blancas intactas y las 9 amarillas en '000000')
    faed_zY = "".join("oooooo" if i in idx_y else chunks95_6[i] for i in range(95))
    register_str_variants(f"faed95_{tname}_zeroY", faed_zY)

# Mascara 'fefefe is 101 010' (6 bits: mantener indices 0, 2, 4 de cada bloque de 6, o poner en 'o' indices 1, 3, 5)
faed_101010_keep = "".join(c[0] + c[2] + c[4] for c in chunks95_6)
faed_010101_keep = "".join(c[1] + c[3] + c[5] for c in chunks95_6)
faed_101010_zero = "".join(c[0] + "o" + c[2] + "o" + c[4] + "o" for c in chunks95_6)
faed_010101_zero = "".join("o" + c[1] + "o" + c[3] + "o" + c[5] for c in chunks95_6)

register_str_variants("faed_101010_keep285", faed_101010_keep)
register_str_variants("faed_010101_keep285", faed_010101_keep)
register_str_variants("faed_101010_zero570", faed_101010_zero)
register_str_variants("faed_010101_zero570", faed_010101_zero)

# Cada grupo de 6 letras de faed convertido a 1 byte usando la mascara o suma o binario (primos b,c,e,g = 1 -> 6 bits = 0..63 Base64!)
B64_STD = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
for rule_name, one_set in [("primes_bceg", set("bceg")), ("comp_adfhi", set("adfhi")),
                           ("odd_acegi", set("acegi")), ("even_bdfh", set("bdfh")),
                           ("high_fghi", set("fghi")), ("low_abcd", set("abcd"))]:
    # 95 valores de 6 bits (0..63) -> 95 caracteres Base64 o ASCII!
    vals6 = [int("".join("1" if ch in one_set else "0" for ch in chk), 2) for chk in chunks95_6]
    b64_95 = "".join(B64_STD[v] for v in vals6)
    ascii_95 = "".join(chr(32 + v) for v in vals6)
    add_seed(f"faed95_6bit_{rule_name}_b64", b64_95.encode())
    add_seed(f"faed95_6bit_{rule_name}_ascii", ascii_95.encode())

# Y lo mismo para DBBI (91 = 13 grupos de 7 bits -> 13 caracteres ASCII de 7 bits!)
chunks13_7 = [DBBI[i*7:(i+1)*7] for i in range(13)]
planes7_13 = [DBBI[i::7] for i in range(7)]
print("\n=== INSPECCION VISUAL DE DBBI: 91 = 13 x 7 (13 CARACTERES ASCII DE 7 BITS!) ===")
for rule_name, one_set in [("primes_bceg", set("bceg")), ("comp_adfhi", set("adfhi")),
                           ("odd_acegi", set("acegi")), ("even_bdfh", set("bdfh")),
                           ("high_fghi", set("fghi")), ("low_abcd", set("abcd"))]:
    vals7_chunk = [int("".join("1" if ch in one_set else "0" for ch in chk), 2) for chk in chunks13_7]
    vals7_plane = [int("".join("1" if ch in one_set else "0" for ch in pln), 2) for pln in ["".join(planes7_13[r][c] for r in range(7)) for c in range(13)]]
    s_chk = "".join(chr(v) if 32 <= v <= 126 else "." for v in vals7_chunk)
    print(f"  DBBI 13x7 [{rule_name:12s}] -> vals={vals7_chunk} | ascii='{s_chk}'")
    add_seed(f"dbbi_13x7_{rule_name}_raw", bytes(vals7_chunk))
    add_seed(f"dbbi_13x7_{rule_name}_str", "".join(map(str, vals7_chunk)).encode())

print(f"\nTotal semillas generadas en Experimento 22: {len(seeds)}")

ORACLES = [
    ("SALPH",  base64.b64decode("U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9zQvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ")),
    ("P32",    base64.b64decode("U2FsdGVkX1+0Wl49gnWTyiimluu7V3+vl7st0gUt9sWDzNLxDmlPMsDSiuW2a46zgKlIi8aaqY5gpJPPEzW1n9n3/26qs4zstWtPKF8Zs/BTNN4IiEh4qu18mdC0NAv4")),
    ("URLBLOB", base64.b64decode("".join((BASE_DIR / "ct_urlblob.txt").read_text().split()))),
    ("COSMIC",  base64.b64decode("".join((BASE_DIR / "ct_cosmic.txt").read_text().split()))),
]

def evp_md5(pw: bytes, salt: bytes):
    d = b""; prev = b""
    while len(d) < 48:
        prev = hashlib.md5(prev + pw + salt).digest()
        d += prev
    return d[:32], d[32:48]

def evp_sha256(pw: bytes, salt: bytes):
    d = hashlib.sha256(pw + salt).digest()
    d2 = hashlib.sha256(d + pw + salt).digest()
    return d, d2[:16]

def check_pt(pt: bytes) -> bool:
    pad = pt[-1]
    if not (1 <= pad <= 16) or pt[-pad:] != bytes([pad]) * pad:
        return False
    body = pt[:-pad]
    if len(body) < 6:
        return False
    pr = sum(1 for b in body if 32 <= b <= 126 or b in (9, 10, 13)) / len(body)
    return pr >= 0.80

hits = []
tested = 0
for sname, sbytes in seeds.items():
    h1 = hashlib.sha256(sbytes).digest()
    h1_hex = h1.hex().encode()
    h2_hex = hashlib.sha256(h1_hex).hexdigest().encode()
    for oname, blob in ORACLES:
        salt = blob[8:16]
        enc  = blob[16:]
        for vname, pwb in [("raw", sbytes), ("sha1_raw", h1), ("sha1_hex", h1_hex), ("sha2_hex", h2_hex)]:
            for kname, kdf in (("MD5", evp_md5), ("SHA256", evp_sha256)):
                key, iv = kdf(pwb, salt)
                pt = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend()).decryptor().update(enc)
                tested += 1
                if check_pt(pt):
                    body = pt[:-pt[-1]]
                    hits.append((oname, sname, vname, kname, body))

# Tambien probar las nuevas semillas de FAED como el 4to ingrediente ('yinyang') en la receta de COSMIC!
yb_top = ["72331477179103127151167191", "23314712777179103151167191", "BYYYBBBYBBB", "0x477", "yellowblueprimes"]
ml_top = ["6108766549978798108108736759668", "610876654997879", "8108108736759668", "matrixsumlist"]
lw_top = ["lastwordsbeforearchichoice", "theone", "ciaobellao"]

yy_from_faed = []
for k, v in seeds.items():
    if "F_chunk6" in k or "F_plane6" in k or "101010" in k:
        try:
            yy_from_faed.append(v.decode("ascii"))
        except Exception:
            pass
yy_from_faed = list(dict.fromkeys(yy_from_faed))

salt_c = ORACLES[3][1][8:16]
enc_c  = ORACLES[3][1][16:]
for yb in yb_top:
    for ml in ml_top:
        for lw in lw_top:
            for yy in yy_from_faed:
                s = yb + ml + lw + yy
                h_hex = hashlib.sha256(s.encode()).hexdigest().encode()
                for kname, kdf in (("MD5", evp_md5), ("SHA256", evp_sha256)):
                    key, iv = kdf(h_hex, salt_c)
                    pt = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend()).decryptor().update(enc_c)
                    tested += 1
                    if check_pt(pt):
                        hits.append(("COSMIC_RECIPE", s[:60], "sha1_hex", kname, pt[:-pt[-1]]))

print(f"Total desencripciones ejecutadas: {tested}")
print(f"Hits encontrados: {len(hits)}")
for h in hits:
    print("★★★ HIT:", h)

