# -*- coding: utf-8 -*-
"""
Experimento 7: El Descubrimiento Yin-Yang 86 Negras vs 86 Blancas (85 #FFFFFF + 1 #FEFEFE)
en el tablero 14x14 de Genesis:
- Sumas por fila y por columna de Negras puras (todas en 3..9, sin 10s, suma=86):
  filas = 58765643787767, cols = 78597535657667
- Sumas por fila y por columna de Blancas puras (todas en 4..9, sin 10s, suma=86):
  filas = 74677689546665, cols = 64646797774775
- Sumas por fila y por columna de Blancas #FFFFFF sin #FEFEFE (suma=85):
  filas = 74677688546665, cols = 64645797774775
Prueba exhaustiva como matrixsumlist y/o yinyang contra los 4 candados AES.
"""
import base64
import hashlib
from itertools import product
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

def evp_bytes_to_key(password_bytes: bytes, salt: bytes):
    d = b""
    prev = b""
    while len(d) < 48:
        prev = hashlib.md5(prev + password_bytes + salt).digest()
        d += prev
    return d[:32], d[32:48]

tested = set()
hits = 0

def test_pw(s: str, label: str):
    global hits
    if not s or s in tested:
        return
    tested.add(s)
    b_utf8 = s.encode("utf-8")
    for mode, pwb in [
        ("ascii", b_utf8),
        ("sha256_hex", hashlib.sha256(b_utf8).hexdigest().encode("ascii")),
        ("sha256_raw", hashlib.sha256(b_utf8).digest()),
    ]:
        for bname, (salt, ct) in BLOBS.items():
            key, iv = evp_bytes_to_key(pwb, salt)
            pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                body = pt[:-pad]
                pr = sum(32 <= b < 127 or b in (9, 10, 13) for b in body) / max(1, len(body))
                if pr >= 0.70:
                    print(f"[!!! AES HIT !!!] {bname} | {label} ({mode}): {s[:70]} -> {body[:90]}")
                    hits += 1

K_ROWS = "58765643787767"
K_COLS = "78597535657667"
W86_ROWS = "74677689546665"
W86_COLS = "64646797774775"
W85_ROWS = "74677688546665"
W85_COLS = "64645797774775"
STD_ROWS = "610876654997879"
STD_COLS = "8108108736759668"

# Tambien convertidos a letras a..i (1->a .. 9->i)
def to_ai(digits_str):
    return "".join(chr(int(ch) - 1 + ord('a')) for ch in digits_str)

print("=== 1. VALORES DE FILAS/COLUMNAS DE NEGRAS (86) Y BLANCAS (86 / 85) EN a..i ===")
for name, d_s in [
    ("K_ROWS", K_ROWS), ("K_COLS", K_COLS),
    ("W86_ROWS", W86_ROWS), ("W86_COLS", W86_COLS),
    ("W85_ROWS", W85_ROWS), ("W85_COLS", W85_COLS),
]:
    ai_s = to_ai(d_s)
    print(f"  {name:10s}: {d_s} -> {ai_s}")
    test_pw(d_s, name)
    test_pw(ai_s, name + "_ai")

# Combinaciones de Yin-Yang (Negras + Blancas)
yinyang_cands = [
    "yinyang", "yingyang",
    "8686", "8685", "8586", "86185", "85186", "86", "172",
    K_ROWS + W86_ROWS, W86_ROWS + K_ROWS,
    K_COLS + W86_COLS, W86_COLS + K_COLS,
    K_ROWS + K_COLS + W86_ROWS + W86_COLS,
    W86_ROWS + W86_COLS + K_ROWS + K_COLS,
    K_ROWS + W85_ROWS, W85_ROWS + K_ROWS,
    K_COLS + W85_COLS, W85_COLS + K_COLS,
    K_ROWS + K_COLS + W85_ROWS + W85_COLS,
    to_ai(K_ROWS + K_COLS), to_ai(W86_ROWS + W86_COLS),
    to_ai(K_ROWS + K_COLS + W86_ROWS + W86_COLS),
]

msl_cands = [
    "matrixsumlist",
    STD_ROWS + STD_COLS,
    STD_COLS + STD_ROWS,
    K_ROWS + K_COLS,
    K_COLS + K_ROWS,
    W86_ROWS + W86_COLS,
    K_ROWS + K_COLS + W86_ROWS + W86_COLS,
]

ybp_cands = [
    "yellowblueprimes",
    "71791511671917233147103127",
    "72331471031277179151167191",
    "72331477179103127151167191",
    "51923711131723",
    "23711131723519",
    "2357",
    "915", "159",
]

lw_cands = [
    "lastwordsbeforearchichoice",
    "ciaobellao",
    "ciaobella",
    "ireallyhopeyouretheoneciaobellao",
    "goodluckneverthelessireallyhopeyouretheoneciaobellao",
    "reinsertingtheprimebasics",
    "returntothesourcecodes",
]

for ybp, msl, lw, yy in product(ybp_cands, msl_cands, lw_cands, yinyang_cands):
    for sep in ("", " "):
        test_pw(sep.join([ybp, msl, lw, yy]), "cosmic_86_grid")

print(f"\nTotal candidatos unicos probados en Experimento 7: {len(tested)} ({len(tested)*12} desencripciones AES) | Hits: {hits}")

