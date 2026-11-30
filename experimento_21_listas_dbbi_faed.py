"""
Experimento 21: Ataque basado en el Hallazgo Critico de que DBBI (91) y FAED (570) son LISTAS DE VALORES (no un entero gigante)
===============================================================================================================================
Fundamento matematico:
En la sopa de SalPhaseIon, el bloque intermedio entre dbbi y faed (el bloque de 104 letras a/b -> 'matrixsumlist')
NO es un numero gigante en base 2, sino una LISTA contigua de valores (bytes/simbolos).
Y dbbi (91 valores en a..i) y faed (570 valores en a..i) tienen distribuciones chi-cuadrado (40.2 y 43.7) imposibles
para un entero en base 9: son LISTAS DE 91 Y 570 VALORES PEQUEÑOS (1..9 o 0..8)!

¿Que representan una lista de 91 valores (1..9) y una lista de 570 valores (1..9) cuando las conectamos con:
- El tablero 14x14 (196 celdas: 86 negras + 86 blancas + 15 azules + 9 amarillas, #FEFEFE en 64 Col-major / 103 Row-major)
- La espiral de Ulam (centrada en el conejo (7,6), donde las 24 celdas de color caen en 8k+7)
- El poema 'Roses are White... Yellow has a number and so does Blue. Go back to the first puzzle piece'?

Hipotesis estructurales que probamos:
1. LONGITUDES DE CORRIDA (Run-Length Encoding / Saltos del Conejo):
   - Cada valor v_i en dbbi (1..9) o faed (1..9) es un SALTO (step) sobre el tablero 14x14 (en espiral Phase 0,
     espiral Ulam desde el conejo (7,6), Col-major o Row-major), o sobre el texto de la sopa / discurso del Arquitecto / poema!
   - En dbbi: la suma de los 91 valores (0..8) es 331, y en (1..9) es 422.
   - Si caminas por el tablero dando saltos v_i (mod 196 o mod 172 o mod 24) empezando desde (0,0), desde el conejo (7,6),
     o desde #FEFEFE (7,4 = 64 Col-major): recolectas 91 bits (de dbbi) o 570 bits (de faed)!
2. PARES / TRIPLETAS DE COORDENADAS O DIGITOS BASE-3 / BASE-9 FIJOS:
   - 570 = 285 pares (2 digitos base-9 -> 0..80 -> ASCII!), o 190 tripletas (3 digitos -> 190 bytes!),
     o 95 sextetas (6 digitos -> 95 caracteres, y 95 es el numero exacto de CEROS del tablero 14x14: 86 blancas + 9 amarillas!).
   - ¡ATENCION A ESE NUMERO!:
     570 = 6 * 95 (y en el tablero 14x14 hay EXACTAMENTE 95 celdas '0' = 86 blancas + 9 amarillas!).
     570 = 3 * 190, 570 = 5 * 114, 570 = 10 * 57, 570 = 15 * 38, 570 = 19 * 30.
   - Y para dbbi: 91 = 7 * 13 (13 palabras/bytes de 7 valores, igual que 'matrixsumlist' que tiene 13 letras!).
3. DIFERENCIAS / DELTAS Y SUMA POR BLOQUES:
   - Sumar cada grupo de 7 o 13 en dbbi -> 13 o 7 numeros!
   - Sumar cada grupo de 6, 10, 15, 19, 30, 38, 57, 95 en faed!
4. EXTRACCION DE TEXTO / CLAVE Y PRUEBA CONTRA LOS 4 ORACULOS (SALPH, P32, URLBLOB, COSMIC).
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

d1 = [ord(c) - ord("a") + 1 for c in DBBI]
d0 = [ord(c) - ord("a") for c in DBBI]
f1 = [ord(c) - ord("a") + 1 for c in FAED]
f0 = [ord(c) - ord("a") for c in FAED]

# Cargar tablero 14x14
img = Image.open(BASE_DIR / "gsmg_repo" / "puzzle.png").convert("RGB")
arr = np.array(img)[:1047, :1048]
ch, cw = 1047 / 14.0, 1048 / 14.0

grid = [["" for _ in range(14)] for _ in range(14)]
for r in range(14):
    for c in range(14):
        sub = arr[int(r*ch)+5:int((r+1)*ch)-5, int(c*cw)+5:int((c+1)*cw)-5]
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

seeds = {}
def add_seed(lbl: str, b: bytes):
    if b and lbl not in seeds:
        seeds[lbl] = b

# 1. Sumas por bloques (listas agrupadas) de DBBI (7x13) y FAED (95x6, 57x10, 38x15, 30x19, 19x30, 15x38, 10x57, 6x95)
for bname, vals1, vals0 in [("dbbi", d1, d0), ("faed", f1, f0)]:
    L = len(vals1)
    divs = [d for d in range(2, L) if L % d == 0]
    for step in divs:
        # Sumas de cada ventana de tamano 'step'
        sums1 = [sum(vals1[i:i+step]) for i in range(0, L, step)]
        sums0 = [sum(vals0[i:i+step]) for i in range(0, L, step)]
        add_seed(f"{bname}_sum1_w{step}_str", "".join(map(str, sums1)).encode())
        add_seed(f"{bname}_sum0_w{step}_str", "".join(map(str, sums0)).encode())
        # Si las sumas caen en rango ASCII o A1Z26:
        add_seed(f"{bname}_sum1_w{step}_a1z26", "".join(chr(ord("a") + ((s - 1) % 26)) for s in sums1).encode())
        add_seed(f"{bname}_sum0_w{step}_a1z26", "".join(chr(ord("a") + (s % 26)) for s in sums0).encode())
        if all(0 <= s <= 255 for s in sums1):
            add_seed(f"{bname}_sum1_w{step}_bytes", bytes(sums1))
            # Offset ASCII (+32, +48, +64)
            add_seed(f"{bname}_sum1_w{step}_ascii32", bytes((s + 32) % 256 for s in sums1))
            add_seed(f"{bname}_sum0_w{step}_ascii32", bytes((s + 32) % 256 for s in sums0))

# 2. Pares en Base-9 (9*a + b) sobre FAED (285 pares) y DBBI (45 pares)
for bname, vals0, vals1 in [("dbbi", d0, d1), ("faed", f0, f1)]:
    pairs_b9 = [vals0[i]*9 + vals0[i+1] for i in range(0, len(vals0)-1, 2)]
    pairs_b10 = [vals1[i]*10 + vals1[i+1] for i in range(0, len(vals1)-1, 2)]
    add_seed(f"{bname}_pairs_b9_bytes", bytes(pairs_b9))
    add_seed(f"{bname}_pairs_b9_plus32", bytes((p + 32) % 256 for p in pairs_b9))
    add_seed(f"{bname}_pairs_b9_plus48", bytes((p + 48) % 256 for p in pairs_b9))
    add_seed(f"{bname}_pairs_b10_bytes", bytes(pairs_b10))
    add_seed(f"{bname}_pairs_b10_plus32", bytes((p + 32) % 256 for p in pairs_b10))

# 3. Saltos del Conejo (dbbi y faed como pasos acumulados sobre el tablero 14x14)
for tname, coords in [("col", col_coords), ("row", row_coords), ("p0", p0_coords), ("ulam", ul_coords)]:
    bits_board = [1 if grid[r][c] in ("K", "B") else 0 for r, c in coords]
    # Solo las 172 Yin-Yang
    yy_bits = [1 if grid[r][c] == "K" else 0 for r, c in coords if grid[r][c] in ("K", "W", "F")]
    for bname, steps_list in [("dbbi1", d1), ("dbbi0", d0), ("faed1", f1), ("faed0", f0)]:
        for start_idx in (0, 63, 64, 102, 103, 163):
            pos = start_idx
            sampled_196 = []
            for st in steps_list:
                pos = (pos + st) % 196
                sampled_196.append(str(bits_board[pos]))
            bstr = "".join(sampled_196)
            add_seed(f"walk196_{tname}_{bname}_s{start_idx}_bin", bstr.encode())
            val_w = int(bstr, 2)
            hx_w = hex(val_w)[2:]
            if len(hx_w) % 2: hx_w = "0" + hx_w
            add_seed(f"walk196_{tname}_{bname}_s{start_idx}_raw", bytes.fromhex(hx_w))
            add_seed(f"walk196_{tname}_{bname}_s{start_idx}_hex", hx_w.encode())

            # Walk sobre las 172 celdas Yin-Yang
            pos_y = start_idx % 172
            sampled_172 = []
            for st in steps_list:
                pos_y = (pos_y + st) % 172
                sampled_172.append(str(yy_bits[pos_y]))
            bstr_y = "".join(sampled_172)
            val_wy = int(bstr_y, 2)
            hx_wy = hex(val_wy)[2:]
            if len(hx_wy) % 2: hx_wy = "0" + hx_wy
            add_seed(f"walk172_{tname}_{bname}_s{start_idx}_raw", bytes.fromhex(hx_wy))
            add_seed(f"walk172_{tname}_{bname}_s{start_idx}_hex", hx_wy.encode())

# 4. Run-Length Encoding (RLE): cada valor en dbbi (d1) es la longitud de una corrida alternante de 0s y 1s!
# ¡OJO! En dbbi la suma de los 91 valores (1..9) es 422, y en (0..8) es 331.
for bname, runs in [("dbbi1", d1), ("dbbi0", d0), ("faed1", f1), ("faed0", f0)]:
    for first_bit in (0, 1):
        rle_bits = "".join(str((first_bit + i) % 2) * r for i, r in enumerate(runs))
        if rle_bits:
            val_r = int(rle_bits, 2)
            hx_r = hex(val_r)[2:]
            if len(hx_r) % 2: hx_r = "0" + hx_r
            add_seed(f"rle_{bname}_fb{first_bit}_raw", bytes.fromhex(hx_r))
            add_seed(f"rle_{bname}_fb{first_bit}_hex", hx_r.encode())
            # Cortar en 64 bytes / 64 bits
            add_seed(f"rle_{bname}_fb{first_bit}_cut64b", rle_bits[:64].encode())

print(f"Total semillas basadas en listas generadas: {len(seeds)}")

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
    if len(sbytes) >= 8 and not sname.endswith(("_str", "_bin", "_hex", "_a1z26")):
        pr_d = sum(1 for b in sbytes if 32 <= b <= 126) / len(sbytes)
        if pr_d >= 0.85:
            print(f"★ LISTA DIRECTA LEGIBLE [{sname}]: {sbytes[:80]}")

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

print(f"Total desencripciones ejecutadas: {tested}")
print(f"Hits encontrados: {len(hits)}")
for h in hits:
    print("★★★ HIT:", h)

