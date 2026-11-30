"""
Experimento 23: El Vector de 13 bytes de DBBI (con ASCII 127 DEL en el Grupo 5) operando sobre matrixsumlist (13) y FAED (95x6)
===============================================================================================================================
Hecho descubierto en Experimento 22:
Al dividir DBBI (91 letras) en 13 grupos de 7 letras (13 x 7 = 91) y aplicar la regla de primos {b,c,e,g}={2,3,5,7}:
- Primos = 1, Compuestos = 0 -> P = [53, 63, 15, 31, 127, 76, 40, 101, 95, 63, 117, 37, 123]
  donde el Grupo 5 ('gebebbg', indices 28..34) es '1111111' = 127 (ASCII 127 = DEL!).
- Compuestos = 1, Primos = 0 -> C = [74, 64, 112, 96, 0, 51, 87, 26, 32, 64, 10, 90, 4]
  donde el Grupo 5 es '0000000' = 0 ('zeroed out'!), y los Grupos 2 y 10 son 64!

¿Que significa tener un caracter ASCII 127 (DEL) / 0 (zero-out) en la posicion 5 (1-based, indice 4 0-based) de un vector de 13 elementos?
1) En un terminal / stream de caracteres, ASCII 127 (DEL / Backspace) BORRA el caracter en esa posicion (o el caracter anterior, indice 3)!
   - Si eliminas el Grupo 5 (indice 4): quedan 12 bytes (o si borra el Grupo 4 Y el 5, quedan 11 bytes!).
   - En 'matrixsumlist' (13 letras): el caracter #5 (indice 4) es 'i' ('matrixsumlist' -> sin 'i' es 'matrxsumlist', o si DEL borra la 'r' anterior -> 'matixsumlist'!).
   - En las sumas de filas/columnas del tablero 14x14: si eliminas la fila/columna de #FEFEFE (r=7, c=4 -> ¡ATENCION!
     c=4 en 0-based ES EL 5TO ELEMENTO, INDICE 4 = LA MISMA POSICION 5 DONDE DBBI TIENE EL 127 DEL / 0 ZERO-OUT!).

¡¡¡MIRA ESA COINCIDENCIA ESTRUCTURAL EXACTA!!!:
- #FEFEFE esta en la columna c=4 (0-based), que es la **5ta columna** (1-based)!
- ¡Y en DBBI (13 grupos de 7), el bloque 'gebebbg' que vale **127 (DEL) / 0 (zero-out)** esta en el **indice 4 (0-based) = 5to grupo (1-based)**!
- ¡Ambos apuntan EXACTAMENTE al indice 4 (0-based) / posicion 5 (1-based)!

Probamos sistematicamente:
1. Operaciones de DEL / zero-out en el indice 4 (5to elemento) y en r=7, c=4 sobre:
   - DBBI (eliminando el 5to grupo 'gebebbg' -> 84 letras = 12 x 7 = 6 x 14, o poniendolo en '0000000').
   - Las sumas de filas y columnas del tablero 14x14 (eliminando o poniendo en 0 la fila r=7 y/o la columna c=4, lo que deja 13 filas y 13 columnas -> exactamente 13 elementos como los 13 grupos de DBBI!).
   - Combinar los 13 grupos de DBBI con las 13 sumas de filas (sin r=7) y las 13 sumas de columnas (sin c=4)!
2. Operaciones de bit-reversal (MSB <-> LSB en cada grupo de 7 bits de DBBI y de 6 bits de FAED, como en el Master Hint de 2023).
3. Evaluar todas las salidas contra SALPH, P32, URLBLOB y COSMIC (tanto directo como en la receta de 4 ingredientes).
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

chunks13_7 = [DBBI[i*7:(i+1)*7] for i in range(13)]
P_13 = [int("".join("1" if c in "bceg" else "0" for c in chk), 2) for chk in chunks13_7]
C_13 = [int("".join("0" if c in "bceg" else "1" for c in chk), 2) for chk in chunks13_7]
# Bit-reversed (LSB first) de cada grupo de 7 bits
P_13_rev = [int("".join("1" if c in "bceg" else "0" for c in chk)[::-1], 2) for chk in chunks13_7]
C_13_rev = [int("".join("0" if c in "bceg" else "1" for c in chk)[::-1], 2) for chk in chunks13_7]

print("P_13 (MSB):    ", P_13)
print("C_13 (MSB):    ", C_13)
print("P_13_rev (LSB):", P_13_rev)
print("C_13_rev (LSB):", C_13_rev)

# Sumas de filas y columnas del tablero 14x14
rows_14 = [6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9]
cols_14 = [8, 10, 8, 10, 8, 7, 3, 6, 7, 5, 9, 6, 6, 8]
k_rows_14 = [5, 8, 7, 6, 5, 6, 4, 3, 7, 8, 7, 7, 6, 7]
k_cols_14 = [7, 8, 5, 9, 7, 5, 3, 5, 6, 5, 7, 6, 6, 7]
w_rows_14 = [7, 4, 6, 7, 7, 6, 8, 9, 5, 4, 6, 6, 6, 5]
w_cols_14 = [6, 4, 6, 4, 6, 7, 9, 7, 7, 7, 4, 7, 7, 5]

# Eliminar la fila r=7 y la columna c=4 (donde esta #FEFEFE (7,4), y c=4 es el indice 4 = Grupo 5 con 127 DEL!)
rows_13_no7 = rows_14[:7] + rows_14[8:]
cols_13_no4 = cols_14[:4] + cols_14[5:]
k_rows_13_no7 = k_rows_14[:7] + k_rows_14[8:]
k_cols_13_no4 = k_cols_14[:4] + k_cols_14[5:]
w_rows_13_no7 = w_rows_14[:7] + w_rows_14[8:]
w_cols_13_no4 = w_cols_14[:4] + w_cols_14[5:]

# Poner en 0 la fila r=7 y la columna c=4 (zero-out en #FEFEFE!)
rows_14_z7 = rows_14[:7] + [0] + rows_14[8:]
cols_14_z4 = cols_14[:4] + [0] + cols_14[5:]

print("\n=== SUMAS CON ZERO-OUT / DEL EN #FEFEFE (r=7, c=4) ===")
print("Rows sin r=7 (13 vals):", "".join(map(str, rows_13_no7)))
print("Cols sin c=4 (13 vals):", "".join(map(str, cols_13_no4)))
print("Rows con r=7=0:        ", "".join(map(str, rows_14_z7)))
print("Cols con c=4=0:        ", "".join(map(str, cols_14_z4)))

seeds = {}
def add_seed(lbl: str, b: bytes):
    if b and lbl not in seeds:
        seeds[lbl] = b

trans_1_9 = str.maketrans("abcdefghio", "1234567890")
trans_0_8 = str.maketrans("abcdefghi", "012345678")

def add_str_forms(prefix: str, s: str):
    if not s:
        return
    add_seed(f"{prefix}_str", s.encode())
    s19 = s.translate(trans_1_9)
    add_seed(f"{prefix}_d19", s19.encode())
    if s19.strip("0") and all(ch.isdigit() for ch in s19):
        v = int(s19)
        hx = hex(v)[2:]
        if len(hx) % 2: hx = "0" + hx
        add_seed(f"{prefix}_int_raw", bytes.fromhex(hx))
        add_seed(f"{prefix}_int_hex", hx.encode())
    if all(c in "abcdefghi" for c in s):
        s08 = s.translate(trans_0_8)
        v9 = int(s08, 9)
        hx9 = hex(v9)[2:]
        if len(hx9) % 2: hx9 = "0" + hx9
        add_seed(f"{prefix}_b9_raw", bytes.fromhex(hx9))
        add_seed(f"{prefix}_b9_hex", hx9.encode())

# 1. Variantes de DBBI aplicando DEL / zero-out en el Grupo 5 ('gebebbg', indices 28..34) y en las otras corridas de primos
# En DBBI las 3 corridas de >=6 primos son:
# - indices 8..13 ('ccbegb', 6 chars)
# - indices 23..35 ('beggegebebbge', 13 chars! que contiene al Grupo 5 'gebebbg'!)
# - indices 64..72 ('beeggecbe', 9 chars, empieza exactamente en el indice 64!)
dbbi_no_grp5      = "".join(chunks13_7[:4] + chunks13_7[5:])              # 84 chars (elimina grupo 5)
dbbi_no_grp4_5    = "".join(chunks13_7[:3] + chunks13_7[5:])              # 77 chars (DEL borra grupo 4 y 5)
dbbi_zero_grp5    = "".join(chunks13_7[:4] + ["ooooooo"] + chunks13_7[5:]) # 91 chars con grupo 5 en '0000000'
dbbi_no_run13     = DBBI[:23] + DBBI[36:]                                 # 78 chars (elimina la corrida de 13 primos!)
dbbi_zero_run13   = DBBI[:23] + ("o"*13) + DBBI[36:]                      # pone en 0 la corrida de 13 primos
dbbi_no_3runs     = DBBI[:8] + DBBI[14:23] + DBBI[36:64] + DBBI[73:]      # elimina las 3 corridas de primos
dbbi_zero_3runs   = DBBI[:8] + ("o"*6) + DBBI[14:23] + ("o"*13) + DBBI[36:64] + ("o"*9) + DBBI[73:]
dbbi_only_3runs   = DBBI[8:14] + DBBI[23:36] + DBBI[64:73]                # solo las 3 corridas (6+13+9 = 28 chars)

for lbl, s in [
    ("dbbi_no_grp5", dbbi_no_grp5),
    ("dbbi_no_grp4_5", dbbi_no_grp4_5),
    ("dbbi_zero_grp5", dbbi_zero_grp5),
    ("dbbi_no_run13", dbbi_no_run13),
    ("dbbi_zero_run13", dbbi_zero_run13),
    ("dbbi_no_3runs", dbbi_no_3runs),
    ("dbbi_zero_3runs", dbbi_zero_3runs),
    ("dbbi_only_3runs", dbbi_only_3runs),
]:
    add_str_forms(lbl, s)

# 2. Vectores de 13 / 12 / 11 bytes de P_13 y C_13 y sus combinaciones con las 13 sumas de filas/columnas
for vname, vec in [("P13", P_13), ("C13", C_13), ("P13rev", P_13_rev), ("C13rev", C_13_rev)]:
    vec_no5   = vec[:4] + vec[5:]   # sin el elemento 5 (127/0)
    vec_no45  = vec[:3] + vec[5:]   # DEL borra el 4 y el 5
    for subname, v in [("full", vec), ("no5", vec_no5), ("no45", vec_no45)]:
        add_seed(f"{vname}_{subname}_bytes", bytes(v))
        add_seed(f"{vname}_{subname}_str", "".join(map(str, v)).encode())
        add_seed(f"{vname}_{subname}_hex", bytes(v).hex().encode())

    # Combinar vec (13 elementos) con rows_13_no7 y cols_13_no4 y con 'matrixsumlist' (13 chars)
    for sname, s13 in [("r13", rows_13_no7), ("c13", cols_13_no4), ("kr13", k_rows_13_no7),
                       ("kc13", k_cols_13_no4), ("wr13", w_rows_13_no7), ("wc13", w_cols_13_no4)]:
        xor_v = [a ^ b for a, b in zip(vec, s13)]
        add_v = [(a + b) % 128 for a, b in zip(vec, s13)]
        sub_v = [(a - b) % 128 for a, b in zip(vec, s13)]
        mul_v = [a * b for a, b in zip(vec, s13)]
        add_seed(f"{vname}_xor_{sname}_b", bytes(xor_v))
        add_seed(f"{vname}_xor_{sname}_s", "".join(map(str, xor_v)).encode())
        add_seed(f"{vname}_add_{sname}_b", bytes(add_v))
        add_seed(f"{vname}_add_{sname}_s", "".join(map(str, add_v)).encode())
        add_seed(f"{vname}_sub_{sname}_b", bytes(sub_v))
        add_seed(f"{vname}_sub_{sname}_s", "".join(map(str, sub_v)).encode())
        add_seed(f"{vname}_mul_{sname}_s", "".join(map(str, mul_v)).encode())
        add_seed(f"{vname}_sumprod_{sname}", str(sum(mul_v)).encode())

# 3. Sumas de filas/columnas con DEL/zero-out en #FEFEFE (r=7, c=4) como candidatos directos y para la receta de COSMIC
msl_fefefe_cands = [
    "".join(map(str, rows_13_no7)) + "".join(map(str, cols_13_no4)),
    "".join(map(str, cols_13_no4)) + "".join(map(str, rows_13_no7)),
    "".join(map(str, rows_13_no7)),
    "".join(map(str, cols_13_no4)),
    "".join(map(str, rows_14_z7)) + "".join(map(str, cols_14_z4)),
    "".join(map(str, cols_14_z4)) + "".join(map(str, rows_14_z7)),
    "".join(map(str, k_rows_13_no7)) + "".join(map(str, k_cols_13_no4)),
    "".join(map(str, w_rows_13_no7)) + "".join(map(str, w_cols_13_no4)),
    "matrxsumlist",  # matrixsumlist sin el 5to char (indice 4 = 'i')
    "matixsumlist",  # matrixsumlist donde DEL en indice 4 borra el char anterior ('r')
]
for idx_m, mc in enumerate(msl_fefefe_cands):
    add_seed(f"msl_fefefe_{idx_m}", mc.encode())

# 4. Corridas de primos y compuestos en FAED (eliminar o poner en 0 las corridas >= 6)
import re
faed_no_pruns   = re.sub(r"[bceg]{6,}", "", FAED)
faed_zero_pruns = re.sub(r"[bceg]{6,}", lambda m: "o"*len(m.group(0)), FAED)
faed_no_cruns   = re.sub(r"[adfhi]{6,}", "", FAED)
faed_zero_cruns = re.sub(r"[adfhi]{6,}", lambda m: "o"*len(m.group(0)), FAED)
# Y el bloque final de 13 compuestos de FAED: 'ahaidhfahiihi' (indices 556..568)
faed_tail13     = FAED[556:569]
faed_no_tail13  = FAED[:556] + FAED[569:]

for lbl, s in [
    ("faed_no_pruns", faed_no_pruns),
    ("faed_zero_pruns", faed_zero_pruns),
    ("faed_no_cruns", faed_no_cruns),
    ("faed_zero_cruns", faed_zero_cruns),
    ("faed_tail13", faed_tail13),
    ("faed_no_tail13", faed_no_tail13),
]:
    add_str_forms(lbl, s)

print(f"Total semillas generadas en Experimento 23: {len(seeds)}")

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

# Probar tambien en la receta de 4 partes de COSMIC usando los nuevos candidatos de DBBI (13x7 con 127 DEL) y MSL (sin r=7, c=4)
yb_cands = [
    "72331477179103127151167191",
    "23314712777179103151167191",
    "BYYYBBBYBBB",
    "0x477",
    "".join(map(str, P_13)),
    "".join(map(str, P_13[:4] + P_13[5:])),
    "".join(map(str, C_13)),
    "".join(map(str, C_13[:4] + C_13[5:])),
    bytes(P_13[:4] + P_13[5:]).decode("ascii"),  # '5?..L(e_?u%{'
]
ml_cands = [
    "6108766549978798108108736759668",
] + msl_fefefe_cands
lw_cands = ["lastwordsbeforearchichoice", "theone", "ciaobellao", "thispassword"]
yy_cands = [
    "yinyang", "yingyang", "86", "8686", "104", "64", "101010", "42",
    "iicecb", "993532", "egdebh", "574528", "eieeec", "595553", "eifgbf", "596726",
    "".join(map(str, k_rows_13_no7)) + "".join(map(str, k_cols_13_no4)),
    "".join(map(str, w_rows_13_no7)) + "".join(map(str, w_cols_13_no4)),
]

salt_c = ORACLES[3][1][8:16]
enc_c  = ORACLES[3][1][16:]
for yb in yb_cands:
    for ml in ml_cands:
        for lw in lw_cands:
            for yy in yy_cands:
                s = yb + ml + lw + yy
                h_hex = hashlib.sha256(s.encode()).hexdigest().encode()
                for kname, kdf in (("MD5", evp_md5), ("SHA256", evp_sha256)):
                    key, iv = kdf(h_hex, salt_c)
                    pt = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend()).decryptor().update(enc_c)
                    tested += 1
                    if check_pt(pt):
                        hits.append(("COSMIC_RECIPE23", s[:60], "sha1_hex", kname, pt[:-pt[-1]]))

print(f"Total desencripciones ejecutadas en Experimento 23: {tested}")
print(f"Hits encontrados: {len(hits)}")
for h in hits:
    print("★★★ HIT:", h)

