#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 234: Transposición en Espiral de faed (95 Ceros) y Derivación dbbisumlist
===================================================================================
1. Transposición de faed (95 bloques de 6 letras = 570 letras) mediante la espiral
   antihoraria de Fase 0 (el verdadero Yin de la Matriz Génesis).
   - Cruce polialfabético con dbbi y decodificación encode_cfob.
2. Extracción de dbbisumlist sobre la matriz 7x13 y 13x7 de dbbi:
   - Siguiendo la regla de matrixsumlist (RowSums + ColSums):
     * Matriz 7x13: RowSums (7) = 55656860496362 + ColSums (13) = 28384237243315343539263338
       -> dbbisumlist_7x13 = "5565686049636228384237243315343539263338"
     * Matriz 13x7: RowSums (13) = 27303243304429282637284325 + ColSums (7) = 69584959537460
       -> dbbisumlist_13x7 = "2730324330442928263728432569584959537460"
   - Conversión de sumas a caracteres ASCII:
     * RowSums 7x13 en ASCII: [55, 65, 68, 60, 49, 63, 62] -> '7AD<1?>'
     * ColSums 13x7 en ASCII: [69, 58, 49, 59, 53, 74, 60] -> 'E:1;5J<'
3. Evaluación contra salph_inner, p32_trailing y la Receta Cósmica.
"""
import base64
import hashlib
import binascii
from pathlib import Path
from Crypto.Cipher import AES

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")

def load_oracle(fn):
    raw = (BASE_DIR / fn).read_bytes().strip()
    try: b = base64.b64decode(raw)
    except: b = raw
    return b[8:16], b[16:]

ORACLES = {
    "salph": load_oracle("ct_salphaseion.txt"),
    "p32": load_oracle("ct_p32_trailing.txt"),
    "cosmic": load_oracle("ct_cosmic.txt"),
}

# 1. Cargar bloques
with open(BASE_DIR / "bloques_salphaseion.json", "r", encoding="utf-8") as f:
    import json
    data = json.load(f)
    dbbi = data["dbbi"]
    faed = data["faed"]

print("==================================================")
print("EXPERIMENTO 234: FAED EN ESPIRAL Y DBBISUMLIST")
print(f"Longitudes: dbbi={len(dbbi)} | faed={len(faed)}")
print("==================================================")

# Matriz Génesis 14x14
GENESIS_GRID = [
    [0, 0, 1, 1, 0, 1, 0, 0, 1, 0, 1, 1, 0, 0],
    [1, 1, 1, 1, 0, 0, 1, 1, 1, 0, 1, 0, 1, 1],
    [1, 1, 0, 1, 1, 1, 0, 1, 0, 0, 1, 0, 0, 1],
    [0, 1, 1, 0, 1, 0, 0, 0, 0, 1, 1, 1, 0, 1],
    [0, 1, 1, 0, 0, 0, 1, 1, 0, 0, 0, 1, 1, 0],
    [1, 0, 0, 1, 1, 0, 0, 0, 1, 0, 0, 0, 1, 1],
    [1, 0, 0, 1, 1, 1, 0, 0, 0, 1, 0, 0, 0, 0],
    [1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0],
    [0, 0, 0, 1, 1, 1, 0, 1, 1, 1, 1, 1, 0, 1],
    [1, 1, 1, 1, 1, 1, 0, 0, 1, 1, 0, 0, 0, 1],
    [1, 1, 0, 1, 0, 0, 0, 0, 0, 1, 1, 0, 1, 1],
    [1, 1, 1, 1, 0, 0, 1, 0, 1, 0, 1, 1, 0, 0],
    [0, 1, 0, 1, 1, 1, 0, 1, 0, 0, 0, 1, 1, 0],
    [0, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 1]
]

# Construir espiral antihoraria de los 95 ceros
def spiral_coords_ccw(n=14):
    coords = []
    top, bottom, left, right = 0, n - 1, 0, n - 1
    while top <= bottom and left <= right:
        for r in range(top, bottom + 1): coords.append((r, left))
        left += 1
        for c in range(left, right + 1): coords.append((bottom, c))
        bottom -= 1
        if left <= right:
            for r in range(bottom, top - 1, -1): coords.append((r, right))
            right -= 1
        if top <= bottom:
            for c in range(right, left - 1, -1): coords.append((top, c))
            top += 1
    return coords

zeros_raster = [(r, c) for r in range(14) for c in range(14) if GENESIS_GRID[r][c] == 0]
zeros_spiral = [pt for pt in spiral_coords_ccw(14) if GENESIS_GRID[pt[0]][pt[1]] == 0]
assert len(zeros_raster) == len(zeros_spiral) == 95

# 95 bloques de 6 letras de faed
blocks_95 = [faed[i*6:(i+1)*6] for i in range(95)]
raster_to_idx = {pt: i for i, pt in enumerate(zeros_raster)}
faed_spiral_blocks = [blocks_95[raster_to_idx[pt]] for pt in zeros_spiral]
faed_spiral = "".join(faed_spiral_blocks)

print(f"faed original (primeros 36):   {faed[:36]}")
print(f"faed en espiral (primeros 36): {faed_spiral[:36]}")

# 2. Calcular dbbisumlist
d_digits = [ord(c) - ord('a') + 1 for c in dbbi]

# 7x13
grid_7x13 = [d_digits[i*13:(i+1)*13] for i in range(7)]
r7 = [sum(row) for row in grid_7x13]
c13 = [sum(grid_7x13[r][c] for r in range(7)) for c in range(13)]
dbbisumlist_7x13 = "".join(map(str, r7)) + "".join(map(str, c13))
ascii_r7 = "".join(chr(x) for x in r7)

# 13x7
grid_13x7 = [d_digits[i*7:(i+1)*7] for i in range(13)]
r13 = [sum(row) for row in grid_13x7]
c7 = [sum(grid_13x7[r][c] for r in range(13)) for c in range(7)]
dbbisumlist_13x7 = "".join(map(str, r13)) + "".join(map(str, c7))
ascii_c7 = "".join(chr(x) for x in c7)

print(f"\ndbbisumlist 7x13 (len {len(dbbisumlist_7x13)}): {dbbisumlist_7x13}")
print(f"ASCII RowSums 7x13: {ascii_r7!r}")
print(f"dbbisumlist 13x7 (len {len(dbbisumlist_13x7)}): {dbbisumlist_13x7}")
print(f"ASCII ColSums 13x7: {ascii_c7!r}")

# 3. Función de prueba contra oráculos
def evp(pw: bytes, salt: bytes, md="md5"):
    out = b""; d_i = b""
    while len(out) < 48:
        h = hashlib.md5() if md == "md5" else hashlib.sha256()
        h.update(d_i + pw + salt)
        d_i = h.digest()
        out += d_i
    return out[:32], out[32:48]

tested = 0
hits = []

def test_cand(s, desc=""):
    global tested
    if not s: return
    tested += 1
    pwb = s.encode() if isinstance(s, str) else s
    for oname, (salt, ct) in ORACLES.items():
        for md in ("md5", "sha256"):
            k, iv = evp(pwb, salt, md)
            try:
                pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                    clean = pt[:-pad]
                    pr = sum(1 for b in clean if 32 <= b < 127 or b in (10, 13)) / max(1, len(clean))
                    if pr >= 0.65:
                        print(f"🎉 BINGO EN {oname} [{md}] con {desc}!")
                        print(f"  Plaintext: {clean}")
                        hits.append((oname, desc, clean))
            except: pass

# Banco de candidatos a probar
candidates = [
    # faed en espiral
    (faed_spiral, "faed_spiral_raw"),
    (hashlib.sha256(faed_spiral.encode()).hexdigest(), "faed_spiral_sha"),
    # dbbisumlist
    (dbbisumlist_7x13, "dbbisumlist_7x13"),
    (hashlib.sha256(dbbisumlist_7x13.encode()).hexdigest(), "dbbisumlist_7x13_sha"),
    (dbbisumlist_13x7, "dbbisumlist_13x7"),
    (hashlib.sha256(dbbisumlist_13x7.encode()).hexdigest(), "dbbisumlist_13x7_sha"),
    # ASCII sums
    (ascii_r7, "ascii_r7"),
    (ascii_c7, "ascii_c7"),
    (ascii_r7 + ascii_c7, "ascii_r7_c7"),
    (ascii_c7 + ascii_r7, "ascii_c7_r7"),
]

# Cruce Vigenère entre faed_spiral y dbbi
def vigenere_mod9(txt, key, mode="sub"):
    res = []
    for i, c in enumerate(txt):
        k = key[i % len(key)]
        v_t = ord(c) - ord('a')
        v_k = ord(k) - ord('a')
        val = (v_t - v_k) % 9 if mode == "sub" else (v_t + v_k) % 9
        res.append(chr(ord('a') + val))
    return "".join(res)

faed_sub_dbbi = vigenere_mod9(faed_spiral, dbbi, "sub")
faed_add_dbbi = vigenere_mod9(faed_spiral, dbbi, "add")

candidates.append((faed_sub_dbbi, "faed_sub_dbbi"))
candidates.append((faed_add_dbbi, "faed_add_dbbi"))
candidates.append((hashlib.sha256(faed_sub_dbbi.encode()).hexdigest(), "faed_sub_dbbi_sha"))
candidates.append((hashlib.sha256(faed_add_dbbi.encode()).hexdigest(), "faed_add_dbbi_sha"))

# Probar candidatos directamente
print("\n[+] Probando candidatos directos...")
for c, desc in candidates:
    test_cand(c, desc)

# Probar en la Receta Cósmica como yellowblueprimes y como yinyang
print("[+] Probando en la Receta Cósmica...")
msl = "6108766549978798108108736759668"
lw = "yourselfselfgoodlucknever"

for ybp in [dbbisumlist_7x13, dbbisumlist_13x7, ascii_r7, ascii_c7, "51923711131723"]:
    for yy in [faed_spiral[:16], faed_spiral[:32], faed_sub_dbbi[:16], "yinyang", "salvation"]:
        for sep in ("", " "):
            receta = f"{ybp}{sep}{msl}{sep}{lw}{sep}{yy}"
            test_cand(receta, f"receta_{ybp[:8]}_{yy[:8]}")
            test_cand(hashlib.sha256(receta.encode()).hexdigest(), f"receta_sha_{ybp[:8]}_{yy[:8]}")

print("\n==================================================")
print(f"RESUMEN EXPERIMENTO 234:")
print(f"Total pruebas ejecutadas: {tested}")
print(f"Hits confirmados: {len(hits)}")
print("==================================================")

