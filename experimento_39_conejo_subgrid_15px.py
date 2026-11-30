"""
Experimento 39: El Nido del Conejo (Sub-cuadricula exacta de 15x15 pixeles)
===========================================================================
Hallazgo Fisico Exacto en puzzle.png:
- Cada celda del tablero 14x14 mide exactamente 75x75 pixeles (excepto el borde derecho/inferior recortado a 72px en x=1047, y=1047).
- La linea roja inferior (#ED1C24) mide exactamente 15 pixeles de alto (y=1047..1061).
- El conejo blanco en el centro esta dibujado sobre una sub-cuadricula exacta de bloques de 15x15 pixeles (cada celda de 75x75 tiene 5x5 = 25 sub-bloques de 15x15 pixeles!).
- En las 7 celdas tocadas por el conejo, el numero de sub-bloques negros (de 25) es un ENTERO EXACTO de 1 a 9:
  * (6,6): 4 negros, 21 blancos (16%)
  * (6,7): 9 negros, 16 blancos (36%)
  * (7,6): 6 negros, 19 blancos (24%)
  * (7,7): 3 negros, 22 blancos (12%)
  --- Las 4 celdas centrales ("the rabbit's nest"): [4, 9, 6, 3] (por filas) / [4, 6, 3, 9] (en espiral) ---
  * (7,8): 9 negros, 16 blancos (36%)
  * (7,9): 4 negros, 21 blancos (16%)
  * (8,6): 2 negros, 23 blancos (8%)
  Total 7 celdas: [4, 9, 6, 3, 9, 4, 2] (suma = 37).

Ademas, en la sub-cuadricula de 15x15px:
- Las 4 celdas centrales (6,6)-(7,7) forman una matriz de 10x10 = 100 bits!
- El conejo completo (gx=32..44, gy=30..39) forma una matriz de 10x13 (o 13x13 con gy=30..42)!
Probamos todas las lecturas (filas, columnas, espiral CCW, sumas de filas/columnas, ASCII 7/8 bits)
contra los 4 oraculos (SALPH, P32, URLBLOB, COSMIC).
"""
import base64
import hashlib
import numpy as np
from pathlib import Path
from PIL import Image
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = Path(__file__).resolve().parent
im = Image.open(BASE_DIR / "puzzle.png").convert("RGB")

def load_blob(filename: str):
    b64 = "".join((BASE_DIR / filename).read_text(encoding="utf-8").split())
    raw = base64.b64decode(b64)
    return raw[8:16], raw[16:]

SALPH_SALT, SALPH_CT = load_blob("ct_salphaseion.txt")
P32_SALT,   P32_CT   = load_blob("ct_p32_trailing.txt")
URL_SALT,   URL_CT   = load_blob("ct_urlblob.txt")
COS_SALT,   COS_CT   = load_blob("ct_cosmic.txt")

ORACLES = [
    ("SALPH",   SALPH_SALT, SALPH_CT),
    ("P32",     P32_SALT,   P32_CT),
    ("URLBLOB", URL_SALT,   URL_CT),
    ("COSMIC",  COS_SALT,   COS_CT),
]

def evp_sha256(pw: bytes, salt: bytes):
    d1 = hashlib.sha256(pw + salt).digest()
    d2 = hashlib.sha256(d1 + pw + salt).digest()
    return d1, d2[:16]

def evp_md5(pw: bytes, salt: bytes):
    d1 = hashlib.md5(pw + salt).digest()
    d2 = hashlib.md5(d1 + pw + salt).digest()
    d3 = hashlib.md5(d2 + pw + salt).digest()
    return d1 + d2, d3

def check_dec(key: bytes, iv: bytes, ct: bytes) -> bytes | None:
    dec = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend()).decryptor()
    last = dec.update(ct[-32:]) + dec.finalize()
    pad = last[-1]
    if not (1 <= pad <= 16) or last[-pad:] != bytes([pad]) * pad:
        return None
    full = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend()).decryptor()
    pt = (full.update(ct) + full.finalize())[:-pad]
    if not pt:
        return None
    pr = sum(1 for b in pt if 32 <= b <= 126 or b in (9, 10, 13)) / len(pt)
    if pr >= 0.75 or b"Salted__" in pt:
        return pt
    return None

def ccw_spiral(mat: np.ndarray) -> list[int]:
    R, C = mat.shape
    vis = np.zeros((R, C), dtype=bool)
    dirs = [(1, 0), (0, 1), (-1, 0), (0, -1)]
    r = c = d = 0
    out = []
    for _ in range(R * C):
        out.append(int(mat[r, c]))
        vis[r, c] = True
        nr, nc = r + dirs[d][0], c + dirs[d][1]
        if not (0 <= nr < R and 0 <= nc < C and not vis[nr, nc]):
            d = (d + 1) % 4
            nr, nc = r + dirs[d][0], c + dirs[d][1]
        r, c = nr, nc
    return out

cands = set()
def add_c(b: bytes | str):
    if isinstance(b, str):
        b = b.encode()
    if b:
        cands.add(b)

# 1. Conteos exactos de sub-bloques 15x15 en las 4 celdas centrales y las 7 celdas del conejo
for s in [
    "4963", "4639", "3694", "9364",
    "21161922", "21192216", "16221921",
    "16362412", "16241236", # porcentajes exactos!
    "4963942", "2493694",
    "21161922162123",
    "difc", "dfci", "difcidb", # en letras a..i (1..9)!
    "90020251350675", "90013506752025", # pixeles negros exactos
    "37", "22", "78", "2278", "7822",
]:
    add_c(s)
    add_c(s.upper())

# 2. Extraer sub-matrices de 15x15px alrededor del conejo:
#    - 10x10: Las 4 celdas centrales exactas (r=6..7, c=6..7 -> gy=30..39, gx=30..39)
#    - 10x15: Las 6 celdas (r=6..7, c=6..8 -> gy=30..39, gx=30..44)
#    - 10x13: El bounding box del cuerpo/cabeza/cola del conejo (gy=30..39, gx=32..44)
#    - 12x13: Incluyendo la pata en r=8 (gy=30..41, gx=32..44)
#    - 13x13: Cuadrado 13x13 del conejo (gy=30..42, gx=32..44)
SUBGRIDS = [
    ("nest_10x10",   30, 40, 30, 40),
    ("rabbit_10x15", 30, 40, 30, 45),
    ("rabbit_10x13", 30, 40, 32, 45),
    ("rabbit_12x13", 30, 42, 32, 45),
    ("rabbit_13x13", 30, 43, 32, 45),
    ("rabbit_7x13a", 30, 37, 32, 45),
    ("rabbit_7x13b", 33, 40, 32, 45),
]

for name, gy0, gy1, gx0, gx1 in SUBGRIDS:
    H, W = gy1 - gy0, gx1 - gx0
    mat = np.zeros((H, W), dtype=int)
    for gy in range(gy0, gy1):
        for gx in range(gx0, gx1):
            col = im.getpixel((gx * 15 + 7, gy * 15 + 7))
            mat[gy - gy0, gx - gx0] = 1 if col == (0, 0, 0) else 0
    
    for inv in (0, 1):
        m = 1 - mat if inv else mat
        # Sumas de filas y columnas (como matrixsumlist del nido del conejo!)
        r_sums = "".join(map(str, m.sum(axis=1)))
        c_sums = "".join(map(str, m.sum(axis=0)))
        add_c(r_sums)
        add_c(c_sums)
        add_c(r_sums + c_sums)
        add_c(c_sums + r_sums)
        
        # Secuencias de bits: por filas, por columnas, y en espiral CCW
        for bits in [m.flatten().tolist(), m.T.flatten().tolist(), ccw_spiral(m)]:
            b_str = "".join(map(str, bits))
            add_c(b_str)
            # Valor entero en hex y bytes
            val = int(b_str, 2)
            if val > 0:
                hx = hex(val)[2:]
                if len(hx) % 2: hx = "0" + hx
                add_c(hx)
                add_c(bytes.fromhex(hx))
            # Grupos de 8 bits y 7 bits a ASCII
            for step in (7, 8):
                chars = [chr(int(b_str[i:i+step], 2)) for i in range(0, len(b_str) - step + 1, step)]
                add_c("".join(chars))

# 3. Combinar las 4 celdas centrales (nest_10x10) y los conteos 4963 / 4639 con dbbi (91 = 7x13)!
# En rabbit_7x13a y rabbit_7x13b tenemos exactamente 91 celdas (7x13), ¡igual que dbbi (91)!
DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
for gy0 in (30, 31, 32, 33, 34):
    # Extraer 7x13 = 91 bits del conejo en (gy0..gy0+7, gx=32..45)
    bits_91 = []
    for gy in range(gy0, gy0 + 7):
        for gx in range(32, 45):
            col = im.getpixel((gx * 15 + 7, gy * 15 + 7))
            bits_91.append(1 if col == (0, 0, 0) else 0)
    # Filtrar DBBI donde bit == 1 o bit == 0, o hacer zero-out ('o'/'0') donde bit == 1!
    s_keep1 = "".join(ch for ch, b in zip(DBBI, bits_91) if b == 1)
    s_keep0 = "".join(ch for ch, b in zip(DBBI, bits_91) if b == 0)
    s_zero1 = "".join("o" if b == 1 else ch for ch, b in zip(DBBI, bits_91))
    s_zero0 = "".join("o" if b == 0 else ch for ch, b in zip(DBBI, bits_91))
    for s in (s_keep1, s_keep0, s_zero1, s_zero0):
        add_c(s)
        d_str = s.translate(str.maketrans("abcdefghio", "1234567890"))
        add_c(d_str)
        if d_str.strip("0") and d_str.isdigit():
            hx = hex(int(d_str))[2:]
            if len(hx) % 2: hx = "0" + hx
            add_c(hx)
            add_c(bytes.fromhex(hx))

print(f"Total candidatos del Nido del Conejo (15x15px) generados: {len(cands)}")

hits = 0
tested = 0
for pw in cands:
    h1_hex = hashlib.sha256(pw).hexdigest().encode()
    h2_hex = hashlib.sha256(h1_hex).hexdigest().encode()
    for oname, salt, ct in ORACLES:
        for p in (pw, h1_hex, h2_hex):
            for kdf in (evp_sha256, evp_md5):
                k, iv = kdf(p, salt)
                tested += 1
                res = check_dec(k, iv, ct)
                if res:
                    hits += 1
                    print(f"[¡¡¡HIT EN {oname}!!!] ({pw[:40]}): {res[:120]}")

# Probar los conteos exactos del nido del conejo en la receta de 4 partes de COSMIC:
MSL = "6108766549978798108108736759668"
for ybp in ["233147127", "77179103151167191", "BYYYBBBYBBB", "200348", "fff2003f48cc", "51923711131723"]:
    for lw in ["lastwordsbeforearchichoice", "theone", "ciaobella", "ciaobellao"]:
        for yy in ["4963", "4639", "4963942", "21161922", "21192216", "16362412", "2278", "7822", "37"]:
            combo = f"{ybp}{MSL}{lw}{yy}".encode()
            for p in (combo, hashlib.sha256(combo).hexdigest().encode()):
                k, iv = evp_sha256(p, COS_SALT)
                tested += 1
                res = check_dec(k, iv, COS_CT)
                if res:
                    hits += 1
                    print(f"[¡¡¡HIT EN COSMIC!!!] ({combo}): {res[:120]}")

print(f"Total decrypts ejecutados: {tested} | Hits: {hits}")

