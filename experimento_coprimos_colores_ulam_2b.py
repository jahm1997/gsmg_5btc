# -*- coding: utf-8 -*-
"""
Experimento 2B:
1. Espiral de Ulam (centro hacia afuera, como en la imagen del usuario) sobre el tablero 14x14 de Genesis
   y sobre los 4 cuadrantes de 7x7 (49 celdas cada uno).
2. Valores Hex de los colores exactos de puzzle.png (#FFF200 amarillo, #3F48CC azul, #FEFEFE celda oculta, #ED1C24 rojo).
3. Numeros coprimos (gcd = 1) con 91, 570, 196, 49, 24 y 210 (criba de primos 2*3*5*7).
"""
import base64
import hashlib
import math
import re
from pathlib import Path
from Crypto.Cipher import AES

BASE_DIR = Path("puzzles/gsmg_5btc")

# Cargar los 4 blobs AES autenticos
BLOBS = {}
for name, fname in [
    ("salph_inner", "ct_salphaseion.txt"),
    ("p32_trailing", "ct_p32_trailing.txt"),
    ("urlblob", "ct_urlblob.txt"),
    ("cosmic", "ct_cosmic.txt"),
]:
    raw = base64.b64decode((BASE_DIR / fname).read_text().strip())
    BLOBS[name] = (raw[8:16], raw[16:])

def evp_bytes_to_key(password_bytes: bytes, salt: bytes):
    d = b""
    prev = b""
    while len(d) < 48:
        prev = hashlib.md5(prev + password_bytes + salt).digest()
        d += prev
    return d[:32], d[32:48]

tested = set()
hits = 0

def test_cand(cand_str: str, label: str):
    global hits
    if not cand_str or cand_str in tested:
        return
    tested.add(cand_str)
    for mode_label, pw_bytes in [
        ("ascii", cand_str.encode("utf-8")),
        ("sha256_hex_lower", hashlib.sha256(cand_str.encode("utf-8")).hexdigest().encode("ascii")),
        ("sha256_hex_upper", hashlib.sha256(cand_str.encode("utf-8")).hexdigest().upper().encode("ascii")),
        ("sha256_raw", hashlib.sha256(cand_str.encode("utf-8")).digest()),
    ]:
        for bname, (salt, ct) in BLOBS.items():
            key, iv = evp_bytes_to_key(pw_bytes, salt)
            pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                body = pt[:-pad]
                printable = sum(32 <= b < 127 or b in (9, 10, 13) for b in body) / max(1, len(body))
                if printable > 0.75:
                    print(f"[!!! REAL HIT !!!] {bname} | {label} ({mode_label}): {cand_str[:60]} -> {body[:80]}")
                    hits += 1

def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

# Extraer la matriz 14x14 exacta de hj_content_matrix.js
mat_js = (BASE_DIR / "hj_content_matrix.js").read_text(encoding="utf-8")
# Extraer las 14 filas de colores/valores en hj_content_matrix.js
print("=== EXTRACCION DEL TABLERO 14x14 DE GENESIS ===")
# Reconstruir la espiral original de Genesis (esquina superior izquierda (0,0), antihoraria hacia adentro)
def genesis_inward_spiral(n=14):
    coords = []
    top, bottom, left, right = 0, n - 1, 0, n - 1
    while top <= bottom and left <= right:
        # Down left col
        for r in range(top, bottom + 1):
            coords.append((r, left))
        left += 1
        # Right bottom row
        for c in range(left, right + 1):
            coords.append((bottom, c))
        bottom -= 1
        # Up right col
        if left <= right:
            for r in range(bottom, top - 1, -1):
                coords.append((r, right))
            right -= 1
        # Left top row
        if top <= bottom:
            for c in range(right, left - 1, -1):
                coords.append((top, c))
            top += 1
    return coords

inward_coords = genesis_inward_spiral(14)
# El mensaje de Genesis es "gsmg.io/theseedisplanted" (24 chars = 192 bits + 4 ceros finales = 196)
msg = "gsmg.io/theseedisplanted"
# Colores de los 24 caracteres (segun WALKTHROUGH):
# Byte indices (1..24):
# Blue (15): 1,2,3,4, 6,7,8, 11,12,13,14, 16,17, 20, 23
# Yellow (9): 5, 9,10, 15, 18,19, 21,22, 24
blue_bytes = {1,2,3,4,6,7,8,11,12,13,14,16,17,20,23}
yellow_bytes = {5,9,10,15,18,19,21,22,24}

cell_color = {} # (r,c) -> 'B' or 'Y' or 'W' or 'K'
for k in range(1, 25):
    sp_idx0 = k * 8 - 1 # 7, 15, 23, ..., 191
    rc = inward_coords[sp_idx0]
    cell_color[rc] = 'B' if k in blue_bytes else 'Y'

# 1. ¿Que pasa si numeramos la espiral de Genesis DESDE EL CENTRO HACIA AFUERA (1..196, estilo Ulam)?
# Es decir, el ultimo paso en el centro (indice 195) es 1, y (0,0) es 196:
outward_coords = list(reversed(inward_coords)) # indice 0 -> 1 en el centro
yellow_outward_1based = []
blue_outward_1based = []
for u_idx1, rc in enumerate(outward_coords, 1):
    col = cell_color.get(rc)
    if col == 'Y':
        yellow_outward_1based.append(u_idx1)
    elif col == 'B':
        blue_outward_1based.append(u_idx1)

print(f"Indices Ulam centro->afuera (1..196) de celdas AMARILLAS: {yellow_outward_1based}")
print(f"  Primos entre las amarillas (centro->afuera): {[x for x in yellow_outward_1based if is_prime(x)]}")
print(f"Indices Ulam centro->afuera (1..196) de celdas AZULES:    {blue_outward_1based}")
print(f"  Primos entre las azules (centro->afuera):    {[x for x in blue_outward_1based if is_prime(x)]}")

# 2. ¿Que pasa si dividimos el 14x14 en 4 cuadrantes de 7x7 y aplicamos la Espiral de Ulam 7x7 (1..49) de la imagen del usuario a cada cuadrante?
def build_ulam_7x7():
    r, c = 3, 3
    coords = [(r, c)]
    dirs = [(0, 1), (-1, 0), (0, -1), (1, 0)]
    step_len = 1
    d_idx = 0
    val = 1
    while val < 49:
        for _ in range(2):
            dr, dc = dirs[d_idx % 4]
            for _ in range(step_len):
                if val >= 49: break
                r += dr
                c += dc
                val += 1
                coords.append((r, c))
            d_idx += 1
        step_len += 1
    return coords

u7_coords = build_ulam_7x7()
u7_num = {rc: i+1 for i, rc in enumerate(u7_coords)}

y_ulam7_primes = []
b_ulam7_primes = []
for (r, c), col in cell_color.items():
    qr, qc = r % 7, c % 7
    num = u7_num[(qr, qc)]
    if is_prime(num):
        if col == 'Y': y_ulam7_primes.append(num)
        elif col == 'B': b_ulam7_primes.append(num)

print(f"\nEn cuadrantes 7x7 con la espiral Ulam de tu imagen (1..49):")
print(f"  Amarillas en primos Ulam 7x7: {y_ulam7_primes}")
print(f"  Azules en primos Ulam 7x7:    {b_ulam7_primes}")

# 3. Probar combinaciones de codigos HEX de colores (#FFF200, #3F48CC, #FEFEFE, #ED1C24) + primos + coprimos
T2 = "matrixsumlist"
T3 = "lastwordsbeforearchichoice"

hex_tokens = [
    "fff2003f48cc", "3f48ccfff200", "fff2003f48ccfefefe", "fefefefff2003f48cc",
    "#fff200#3f48cc", "25524206372204", "63722042552420",
    # Primos en centro->afuera:
    "".join(map(str, [x for x in yellow_outward_1based if is_prime(x)] + [x for x in blue_outward_1based if is_prime(x)])),
    "".join(map(str, [x for x in blue_outward_1based if is_prime(x)] + [x for x in yellow_outward_1based if is_prime(x)])),
    "".join(map(str, sorted([x for x in yellow_outward_1based + blue_outward_1based if is_prime(x)]))),
    # Primos en Ulam 7x7:
    "".join(map(str, y_ulam7_primes + b_ulam7_primes)),
    "".join(map(str, b_ulam7_primes + y_ulam7_primes)),
]

for tok in hex_tokens:
    for case_tok in (tok, tok.upper()):
        test_cand(case_tok, "hex_or_ulam")
        for t4 in ["yinyang", "01", "10", "fefefe", "ffffff000000", "000000ffffff", ""]:
            test_cand(f"{case_tok}{T2}{T3}{t4}", "4part_hex_ulam")
            test_cand(f"{case_tok} {T2} {T3} {t4}".strip(), "4part_hex_ulam_sp")

print(f"\nTotal candidatos probados en 2B: {len(tested)} | Hits reales (>75% ASCII): {hits}")

