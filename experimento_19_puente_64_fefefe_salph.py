"""
Experimento 19: El Puente Exacto '#FEFEFE = 64 (Col-major) = 104 (Row-major)' + 86/86 Yin-Yang -> salph_inner
=============================================================================================================
Descubrimiento estructural:
La unica celda #FEFEFE del tablero 14x14 esta en (r=7, c=4) (0-indexed):
- En lectura por COLUMNAS (Col-major, igual que el primer tramo hacia abajo de Phase 0):
  Su indice 1-based es EXACTAMENTE: 4 * 14 + 7 + 1 = 64 (= 2^6, el arbol de factores 64 -> 4x16 -> 2^6,
  y la posicion exacta 64 donde aparece la 'z' que corta salph_inner en 64 + 64 e inserta 'enter'!).
- En lectura por FILAS (Row-major):
  Su indice es 7 * 14 + 4 + 1 = 103 (o 104 contando desde 1 con el offset de la pista 'hundred FOUR = 104 is the fefefe square').

Probamos contra salph_inner (y también cambiando el corte z@64 del propio base64 de salph_inner):
1. Tiras binarias de las 196 celdas y de las 172 celdas (86 negras / 86 blancas) leidas en Col-major, Row-major,
   Espiral Phase 0 y Espiral Ulam (7,6):
   - Con zero-out / corte en el bit 64 (indice 63 0-based) y/o bit 103/104.
   - Partidas en dos mitades desde el indice 64 (64 bits + 64 bits = 128 bits = 16 bytes, o 64 + resto).
   - XOR entre las dos mitades de 86 bits (86 negras vs 86 blancas, o primera mitad de 86 vs segunda mitad de 86).
2. Variantes del propio base64 de salph_inner donde 'z' en la posicion 64 es el ancla de zero-out:
   - ¿Que pasa si 'z' en la posicion 64 NO era parte del base64 sino un separador z, y el caracter 64 fue 'zeroed out'
     (reemplazado por 'A'='000000' o '0') o por uno de los 64 caracteres base64? (Probamos los 64 posibles caracteres
     base64 en la posicion 64 contra todas las claves candidatas!).
"""
import base64
import hashlib
import numpy as np
from pathlib import Path
from PIL import Image
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = Path(__file__).resolve().parent

# 1. Extraer tablero 14x14 exacto
img = Image.open(BASE_DIR / "gsmg_repo" / "puzzle.png").convert("RGB")
arr = np.array(img)[:1047, :1048]
ch, cw = 1047 / 14.0, 1048 / 14.0

grid = [["" for _ in range(14)] for _ in range(14)]
for r in range(14):
    for c in range(14):
        sub = arr[int(r*ch)+5:int((r+1)*ch)-5, int(c*cw)+5:int((c+1)*cw)-5]
        sr, sg, sb = sub[...,0].astype(int), sub[...,1].astype(int), sub[...,2].astype(int)
        if ((sr == 254) & (sg == 254) & (sb == 254)).sum() > 100:
            grid[r][c] = "F"  # (7,4) -> Col-major 64!
        elif ((sr > 30) & (sr < 100) & (sg > 40) & (sg < 110) & (sb > 160)).sum() > 1500:
            grid[r][c] = "B"
        elif ((sr > 200) & (sg > 200) & (sb < 100)).sum() > 1500:
            grid[r][c] = "Y"
        elif ((sr < 30) & (sg < 30) & (sb < 30)).mean() > 0.5:
            grid[r][c] = "K"
        else:
            grid[r][c] = "W"

# Recorridos
col_coords = [(r, c) for c in range(14) for r in range(14)]
row_coords = [(r, c) for r in range(14) for c in range(14)]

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

p0_coords = ccw_spiral(14)
ul_coords = ulam_ccw(14, 14, 7, 6)

# Verificar indice 64 en Col-major
assert col_coords[63] == (7, 4) and grid[7][4] == "F", "Error en verificacion Col-major = 64"
print("VERIFICADO: #FEFEFE en (7,4) es EXACTAMENTE la celda #64 (1-based) en lectura por columnas (Col-major)!")

# Generar candidatos derivados de la operacion 86/86 + corte z@64 + #FEFEFE
candidates = {}

def add_cand(name: str, val_bytes: bytes):
    if val_bytes and name not in candidates:
        candidates[name] = val_bytes

for tname, coords in [("col", col_coords), ("row", row_coords), ("p0", p0_coords), ("ulam", ul_coords)]:
    # A) 196 bits (1 = K/B, 0 = W/F/Y)
    bits196 = "".join("1" if grid[r][c] in ("K", "B") else "0" for r, c in coords)
    # Zero-out en F (poner F=1 o eliminar F -> 195 bits)
    idx_f = coords.index((7, 4))
    bits196_flipF = bits196[:idx_f] + "1" + bits196[idx_f+1:]
    bits196_delF  = bits196[:idx_f] + bits196[idx_f+1:]
    # Partir en 64 (primeros 64 bits = 8 bytes, siguientes 64 bits = 8 bytes, o desde idx_f)
    b64_first = bits196[:64]
    b64_second = bits196[64:128]
    b64_fromF = bits196[idx_f:idx_f+64]
    b128_first = bits196[:128]

    for lbl, bstr in [
        (f"{tname}_196_str", bits196),
        (f"{tname}_196_flipF_str", bits196_flipF),
        (f"{tname}_196_delF_str", bits196_delF),
        (f"{tname}_64a_str", b64_first),
        (f"{tname}_64b_str", b64_second),
        (f"{tname}_64F_str", b64_fromF),
        (f"{tname}_128_str", b128_first),
    ]:
        add_cand(lbl, bstr.encode())
        if len(bstr) % 8 == 0 and len(bstr) > 0:
            raw_b = int(bstr, 2).to_bytes(len(bstr)//8, "big")
            add_cand(lbl + "_raw", raw_b)
            add_cand(lbl + "_hex", raw_b.hex().encode())

    # XOR de los dos bloques de 64 bits (como en el audio de Decentraland: partir en 2 canales e invertir/mezclar)
    xor64 = int(b64_first, 2) ^ int(b64_second, 2)
    add_cand(f"{tname}_xor64_raw", xor64.to_bytes(8, "big"))
    add_cand(f"{tname}_xor64_hex", f"{xor64:016x}".encode())
    add_cand(f"{tname}_xor64_bin", f"{xor64:064b}".encode())

    # B) 172 bits Yin-Yang (86 K vs 86 W/F, excluyendo las 24 B/Y)
    yy_coords = [(r, c) for r, c in coords if grid[r][c] in ("K", "W", "F")]
    idx_f_yy = yy_coords.index((7, 4))
    for pol_name, k_bit in [("K1", "1"), ("K0", "0")]:
        w_bit = "0" if k_bit == "1" else "1"
        yy172 = "".join(k_bit if grid[r][c] == "K" else w_bit for r, c in yy_coords)
        # Eliminar F (deja 171 bits: 86 K y 85 W)
        yy171_delF = yy172[:idx_f_yy] + yy172[idx_f_yy+1:]
        # Invertir F (convierte F en K -> 87 vs 85)
        yy172_flipF = yy172[:idx_f_yy] + k_bit + yy172[idx_f_yy+1:]
        # Cortar en 64: primeros 64 bits, segundos 64 bits, o cortar en dos mitades exactas de 86 bits!
        yy_half1 = yy172[:86]
        yy_half2 = yy172[86:]
        yy_xor86 = int(yy_half1, 2) ^ int(yy_half2, 2)
        yy_64a   = yy172[:64]
        yy_64b   = yy172[64:128]
        yy_xor64 = int(yy_64a, 2) ^ int(yy_64b, 2)

        for lbl, s in [
            (f"{tname}_yy172_{pol_name}", yy172),
            (f"{tname}_yy171_delF_{pol_name}", yy171_delF),
            (f"{tname}_yy172_flipF_{pol_name}", yy172_flipF),
            (f"{tname}_yy86a_{pol_name}", yy_half1),
            (f"{tname}_yy86b_{pol_name}", yy_half2),
            (f"{tname}_yy_xor86_bin_{pol_name}", f"{yy_xor86:086b}"),
            (f"{tname}_yy_xor86_hex_{pol_name}", f"{yy_xor86:022x}"),
            (f"{tname}_yy_xor86_dec_{pol_name}", str(yy_xor86)),
            (f"{tname}_yy64a_{pol_name}", yy_64a),
            (f"{tname}_yy64b_{pol_name}", yy_64b),
            (f"{tname}_yy_xor64_hex_{pol_name}", f"{yy_xor64:016x}"),
        ]:
            add_cand(lbl, s.encode())
        add_cand(f"{tname}_yy64a_raw_{pol_name}", int(yy_64a, 2).to_bytes(8, "big"))
        add_cand(f"{tname}_yy64b_raw_{pol_name}", int(yy_64b, 2).to_bytes(8, "big"))
        add_cand(f"{tname}_yy_xor64_raw_{pol_name}", yy_xor64.to_bytes(8, "big"))

    # C) Posiciones de las 86 negras y 86 blancas en el recorrido (1-based y 0-based)
    k_pos1 = "".join(str(i+1) for i, (r, c) in enumerate(coords) if grid[r][c] == "K")
    w_pos1 = "".join(str(i+1) for i, (r, c) in enumerate(coords) if grid[r][c] in ("W", "F"))
    add_cand(f"{tname}_kpos1", k_pos1.encode())
    add_cand(f"{tname}_wpos1", w_pos1.encode())
    add_cand(f"{tname}_kwpos1", (k_pos1 + w_pos1).encode())

# D) Combinaciones con 'enter', 'thispassword', 'ourfirsthintisyourlastcommand', 'fourfirsthintisyourlastcommand', y 8k+7
base_tokens = [
    "thispassword", "enter", "enterthispassword", "thispasswordenter",
    "ourfirsthintisyourlastcommand", "fourfirsthintisyourlastcommand",
    "shabefourfirsthintisyourlastcommand", "anstoo", "shabefanstoo",
    "72331477179103127151167191", "23314712777179103151167191",
    "BYYYBBBYBBB", "10001110111", "0x477", "477", "1143",
    "100010011101110011111101", "89DCFD", "0x89DCFD",
    "6108766549978798108108736759668",
    "5876564378776778597535657667",
    "7467768954666564646797774775",
    "58765643787767785975356576677467768954666564646797774775",
    "64", "104", "103", "64104", "10464", "101010", "42", "fefefe", "FEFEFE",
]
for bt in base_tokens:
    add_cand(f"tok_{bt}", bt.encode())
    # Zero-out con DEL (ASCII 127) o '0' en mitad / con enter
    add_cand(f"tok_{bt}_del", (bt + "\x7f").encode("latin1"))
    add_cand(f"tok_del_{bt}", ("\x7f" + bt).encode("latin1"))

print(f"Total semillas candidatas generadas: {len(candidates)}")

# Preparar los 4 oraculos (salph_inner, p32_trailing, urlblob, cosmic)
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

def is_readable(pt: bytes) -> bool:
    pad = pt[-1]
    if not (1 <= pad <= 16) or pt[-pad:] != bytes([pad]) * pad:
        return False
    body = pt[:-pad]
    if len(body) < 6:
        return False
    pr = sum(1 for b in body if 32 <= b <= 126 or b in (9, 10, 13)) / len(body)
    return pr >= 0.80

hits = []
for cname, cbytes in list(candidates.items()):
    # Variantes de KDF input: directo, sha256 raw, sha256 hex, double sha256 hex (por los DOS 'shabef'!)
    h1 = hashlib.sha256(cbytes).digest()
    h1_hex = h1.hex().encode()
    h2_from_raw = hashlib.sha256(h1).digest()
    h2_from_raw_hex = h2_from_raw.hex().encode()
    h2_from_hex = hashlib.sha256(h1_hex).digest()
    h2_from_hex_hex = h2_from_hex.hex().encode()

    pw_variants = [
        ("raw", cbytes),
        ("sha1_raw", h1),
        ("sha1_hex", h1_hex),
        ("sha2_raw_raw", h2_from_raw),
        ("sha2_raw_hex", h2_from_raw_hex),
        ("sha2_hex_raw", h2_from_hex),
        ("sha2_hex_hex", h2_from_hex_hex),
    ]

    for oname, blob in ORACLES:
        salt = blob[8:16]
        enc  = blob[16:]
        for vname, pwb in pw_variants:
            for kname, kdf in (("MD5", evp_md5), ("SHA256", evp_sha256)):
                key, iv = kdf(pwb, salt)
                pt = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend()).decryptor().update(enc)
                if is_readable(pt):
                    body = pt[:-pt[-1]]
                    hits.append((oname, cname, vname, kname, body))

# PARTE 2: ¿Y si el caracter #64 ('z') de salph_inner fue alterado por el separador 'z' de la sopa?
# En la sopa: ...efvdrd9z[enter_binary]QvX0t8...
# La mitad 2 tiene 64 chars (QvX0t8...). La mitad 1 sin la 'z' tiene 63 chars (U2FsdGV...efvdrd9).
# Si 'z' era un separador de la sopa y el caracter 64 fue 'zeroed out' (o sustituido por 'z'),
# probemos los 64 posibles caracteres Base64 en la posicion 64 contra las claves principales!
B64_ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
PART1_63 = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9"
PART2_64 = "QvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ"

top_pws = []
for bt in base_tokens:
    b = bt.encode()
    h1 = hashlib.sha256(b).digest()
    h1x = h1.hex().encode()
    top_pws.extend([(bt+"_raw", b), (bt+"_sha_raw", h1), (bt+"_sha_hex", h1x),
                    (bt+"_sha2_hex", hashlib.sha256(h1x).hexdigest().encode())])

for ch64 in B64_ALPHABET:
    blob_alt = base64.b64decode(PART1_63 + ch64 + PART2_64)
    salt_alt = blob_alt[8:16]
    enc_alt  = blob_alt[16:]
    for pwl, pwb in top_pws:
        for kname, kdf in (("MD5", evp_md5), ("SHA256", evp_sha256)):
            key, iv = kdf(pwb, salt_alt)
            pt = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend()).decryptor().update(enc_alt)
            if is_readable(pt):
                body = pt[:-pt[-1]]
                hits.append((f"SALPH_ch64={ch64}", pwl, "alt64", kname, body))

print(f"Pruebas completadas. Hits legibles: {len(hits)}")
for h in hits:
    print("★★★ HIT:", h)

