# -*- coding: utf-8 -*-
"""
Experimento 77: Investigacion del vector 'VIC YOU WON' descubierto en DBBI - M91.
- Posiciones {1}, {4}, {21} de diff_fwd deletrean 'V I C'.
- Posicion 22..27 deletrea 'Y O U W O N'.
- Los 64 caracteres siguientes forman un bloque de 64 (8x8).
Probamos permutaciones, lecturas de grilla 8x8 (filas, columnas, espiral),
el alfabeto VIC 'FUBCDORA.LETHINGKYMVPS.JQZXW', y los 4 candados AES.
"""
import base64
import hashlib
from pathlib import Path
from Crypto.Cipher import AES

BASE_DIR = Path("puzzles/gsmg_5btc")

BLOBS = {}
for name, fname in [
    ("salph_inner", "ct_salphaseion.txt"),
    ("p32_trailing", "ct_p32_trailing.txt"),
    ("urlblob", "ct_urlblob.txt"),
    ("cosmic", "ct_cosmic.txt"),
]:
    raw = base64.b64decode((BASE_DIR / fname).read_text().strip())
    BLOBS[name] = (raw[8:16], raw[16:])

DIFF_FWD = "vozijbdtiqbrgveomznbcyouwonxcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga"
PREFIX_21 = DIFF_FWD[:21]
YOUWON = DIFF_FWD[21:27]
TAIL_64 = DIFF_FWD[27:]

VIC_ALPHABET = "FUBCDORA.LETHINGKYMVPS.JQZXW"

def evp_md5(pw: bytes, salt: bytes):
    d = b""
    prev = b""
    while len(d) < 48:
        prev = hashlib.md5(prev + pw + salt).digest()
        d += prev
    return d[:32], d[32:48]

def evp_sha256(pw: bytes, salt: bytes):
    d = hashlib.sha256(pw + salt).digest()
    d2 = hashlib.sha256(d + pw + salt).digest()
    return d, d2[:16]

tested_str = set()
hits = 0

def test_pw(s: str, label: str):
    global hits
    if not s or s in tested_str:
        return
    tested_str.add(s)
    b = s.encode("utf-8")
    h1_hex = hashlib.sha256(b).hexdigest().encode("ascii")
    h1_raw = hashlib.sha256(b).digest()
    h2_hex = hashlib.sha256(h1_hex).hexdigest().encode("ascii")

    for mode, pwb in [
        ("raw", b),
        ("sha256_hex", h1_hex),
        ("sha256_raw", h1_raw),
        ("sha256x2_hex", h2_hex),
    ]:
        for bname, (salt, ct) in BLOBS.items():
            for kdf_name, kdf_fn in [("md5", evp_md5), ("sha256", evp_sha256)]:
                key, iv = kdf_fn(pwb, salt)
                pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                    body = pt[:-pad]
                    pr = sum(32 <= x < 127 or x in (9, 10, 13) for x in body) / max(1, len(body))
                    if pr >= 0.70:
                        print(f"[¡¡¡BINGO!!!] {bname} | {kdf_name} | {mode} | {label} -> {body[:100]}")
                        hits += 1

# 1. Cadenas directas de la estructura
cands = [
    DIFF_FWD,
    DIFF_FWD.upper(),
    PREFIX_21,
    PREFIX_21.upper(),
    YOUWON,
    YOUWON.upper(),
    TAIL_64,
    TAIL_64.upper(),
    "vicyouwon",
    "VICYOUWON",
    "vic_you_won",
    "vicyouwon" + TAIL_64,
    YOUWON + TAIL_64,
    PREFIX_21 + YOUWON,
]
for c in cands:
    test_pw(c, "direct_diff")

# 2. Rejilla 8x8 de TAIL_64
grid_8x8 = [TAIL_64[i*8:(i+1)*8] for i in range(8)]
print("Rejilla 8x8 de TAIL_64:")
for row in grid_8x8:
    print(" ", row)

# Columnas de la rejilla 8x8
cols_8x8 = ["".join(grid_8x8[r][c] for r in range(8)) for c in range(8)]
test_pw("".join(cols_8x8), "tail64_cols")
test_pw("".join(cols_8x8).upper(), "tail64_cols_upper")

# Diagonales
diag1 = "".join(grid_8x8[i][i] for i in range(8))
diag2 = "".join(grid_8x8[i][7-i] for i in range(8))
test_pw(diag1, "tail64_diag1")
test_pw(diag2, "tail64_diag2")
test_pw(diag1 + diag2, "tail64_diags")

# Espiral 8x8 en TAIL_64
def spiral_8x8(g):
    res = []
    top, bottom, left, right = 0, 7, 0, 7
    while top <= bottom and left <= right:
        for c in range(left, right + 1): res.append(g[top][c])
        top += 1
        for r in range(top, bottom + 1): res.append(g[r][right])
        right -= 1
        if top <= bottom:
            for c in range(right, left - 1, -1): res.append(g[bottom][c])
            bottom -= 1
        if left <= right:
            for r in range(bottom, top - 1, -1): res.append(g[r][left])
            left += 1
    return "".join(res)

spiral_fwd = spiral_8x8(grid_8x8)
test_pw(spiral_fwd, "tail64_spiral_cw")
test_pw(spiral_fwd[::-1], "tail64_spiral_cw_rev")

# 3. Y si 'tail_64' o 'vicyouwon' es el 'yinyang' faltante en la ecuacion de 4 partes?
YBP_LIST = ["yellowblueprimes", "BBBYBBBYBBY", "bbbybbbybby", "11101110110", "0x776", "776"]
MSL_LIST = ["matrixsumlist", "6108766549978798108108736759668", "610876654997879", "8108108736759668"]
LW_LIST = ["lastwordsbeforearchichoice", "theone", "ciaobella", "ciaobellao"]
YY_LIST = [
    "vicyouwon", "youwon", TAIL_64, "".join(cols_8x8),
    diag1 + diag2, spiral_fwd, "vic", "vicyouwon" + TAIL_64
]

for ybp in YBP_LIST:
    for msl in MSL_LIST:
        for lw in LW_LIST:
            for yy in YY_LIST:
                for sep in ("", " "):
                    test_pw(sep.join([ybp, msl, lw, yy]), "cosmic_vic_recipe")

print(f"\nTotal strings evaluados en Experimento 77: {len(tested_str)} ({len(tested_str)*32} descifrados AES) | Hits: {hits}")

