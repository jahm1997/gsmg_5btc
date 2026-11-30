"""
Experimento 40: Cruce Aritmetico y Zero-Out de la Clave de 7 Celdas del Conejo [4,9,6,3,9,4,2]
y los Numeros Hex (200, 348, 124) sobre DBBI (91 = 13x7) y FAED (570)
==============================================================================================
1. En puzzle.png, el conejo toca exactamente 7 celdas con conteos de sub-bloques (15x15px):
   K_7 = [4, 9, 6, 3, 9, 4, 2] (y las 4 centrales K_4 = [4, 9, 6, 3] / [4, 6, 3, 9]).
2. DBBI tiene 91 = 13 x 7 digitos (1..9).
   ¿Que pasa cuando aplicamos K_7 sobre cada uno de los 13 bloques de 7 de DBBI (y sobre FAED):
   - Donde DBBI[i] == K[i % len(K)], el caracter se hace '0' ('o') ("zeroed out"!)
   - Resta / Suma mod 9 y mod 10 entre DBBI y K_7 (donde el resultado 0 es el cero faltante 'o'!)
   - XOR entre los 13 bloques de 7 bits de DBBI y la mascara del conejo!
3. Tambien inspeccionamos toda la parte inferior de puzzle.png (logo GSMG, texto, QR) por si hay
   un segundo bloque o anomalia de pixeles como #FEFEFE.
"""
import base64
import hashlib
import numpy as np
from pathlib import Path
from PIL import Image
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = Path(__file__).resolve().parent

DBBI = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
FAED = (
    "faedggeedfcbdabhhggcadcfeddgfdgbgigaaedggiafaecghggcdaiheha"
    "hbahigceifgbfgefgaifabifagaegeacgbbeagfggeeggafbacgfcdbeiffaafcidahgdeefghhcggaegdebhhegeghcegadfbdiagefcicggifdcgaaggfbigaicfbhecaecbceiaiceb"
    "gbgiecdeggfgegaedggfiiciiififhggcgfgdcdggefcbeeigefibgibgggh"
    "hfbcgifdehedfdagicdbhicgaiedaeh"
    "ahghhcihdghfhbiicecbiichihiiigiddgehhdfdchcbafgfbhahe"
    "agegecafehgcfggggcagfhhghbaihidiehhfdeggdgcih"
    "gggggh"
    "adahigigbgecgedfcdggaccdehiicigfbffhggaeidbbeibbeiifdgfdhi"
    "eeeieeeci"
    "fdgdahdiggfhegfiaffigg"
    "bcbceh"
    "ceabfbed"
    "biibfbfdedee"
    "hgigfaaigg"
    "agbeiichiedifbehgbccahh"
    "biibibbib"
    "dcbaha"
    "idhfahiihic"
)

d_vals = [ord(c) - ord("a") + 1 for c in DBBI]
f_vals = [ord(c) - ord("a") + 1 for c in FAED]

KEYS = {
    "k7_row":    [4, 9, 6, 3, 9, 4, 2],
    "k7_rev":    [2, 4, 9, 3, 6, 9, 4],
    "k7_spiral": [4, 6, 3, 9, 9, 4, 2],
    "k7_col":    [4, 6, 2, 9, 3, 9, 4],
    "k4_row":    [4, 9, 6, 3],
    "k4_spiral": [4, 6, 3, 9],
    "k_yb":      [2, 0, 0, 3, 4, 8],
    "k_ryb":     [1, 2, 4, 2, 0, 0, 3, 4, 8],
    "k_rgb_yb":  [2, 5, 5, 2, 4, 2, 0, 6, 3, 7, 2, 2, 0, 4], # 14 digitos exactos!
}

cands = set()
def add_c(b: bytes | str):
    if isinstance(b, str):
        b = b.encode()
    if b:
        cands.add(b)

def add_field_decode(s_digits: str):
    add_c(s_digits)
    s_clean = s_digits.lstrip("0")
    if s_clean and s_clean.isdigit():
        val = int(s_clean)
        hx = hex(val)[2:]
        if len(hx) % 2:
            hx = "0" + hx
        add_c(hx)
        try:
            raw = bytes.fromhex(hx)
            add_c(raw)
        except Exception:
            pass

for kname, kvec in KEYS.items():
    L = len(kvec)
    for bname, vals in [("dbbi", d_vals), ("faed", f_vals)]:
        # 1. Zero-out donde vals[i] == kvec[i % L] (o donde vals[i] in set(kvec))
        z_pos = "".join("0" if vals[i] == kvec[i % L] else str(vals[i]) for i in range(len(vals)))
        add_field_decode(z_pos)
        
        # 2. Resta mod 10: (vals[i] - kvec[i % L]) % 10
        sub_m10 = "".join(str((vals[i] - kvec[i % L]) % 10) for i in range(len(vals)))
        add_field_decode(sub_m10)
        
        # 3. Resta mod 10 inversa: (kvec[i % L] - vals[i]) % 10
        rsub_m10 = "".join(str((kvec[i % L] - vals[i]) % 10) for i in range(len(vals)))
        add_field_decode(rsub_m10)
        
        # 4. Suma mod 10: (vals[i] + kvec[i % L]) % 10
        add_m10 = "".join(str((vals[i] + kvec[i % L]) % 10) for i in range(len(vals)))
        add_field_decode(add_m10)
        
        # 5. Resta mod 9 (0..8): ((vals[i] - kvec[i % L]) % 9)
        sub_m9 = "".join(str((vals[i] - kvec[i % L]) % 9) for i in range(len(vals)))
        add_field_decode(sub_m9)
        # En base 9 a entero -> hex -> bytes
        v9 = int(sub_m9, 9)
        if v9 > 0:
            hx9 = hex(v9)[2:]
            if len(hx9) % 2: hx9 = "0" + hx9
            add_c(hx9)
            add_c(bytes.fromhex(hx9))

        # 6. Filtrar (eliminar) las posiciones donde vals[i] == kvec[i % L]
        filt = "".join(str(vals[i]) for i in range(len(vals)) if vals[i] != kvec[i % L])
        add_field_decode(filt)

# Tambien: k_rgb_yb = [2, 5, 5, 2, 4, 2, 0, 6, 3, 7, 2, 2, 0, 4] tiene EXACTAMENTE 14 digitos!
# ¡Igual que las 14 filas y 14 columnas de matrixsumlist!
rows_14 = [6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9]
cols_14 = [8, 10, 8, 10, 8, 7, 3, 6, 7, 5, 9, 6, 6, 8]
rgb_yb_14 = [2, 5, 5, 2, 4, 2, 0, 6, 3, 7, 2, 2, 0, 4]
for vec14 in [rows_14, cols_14]:
    s_plus = "".join(str(a + b) for a, b in zip(vec14, rgb_yb_14))
    s_xor  = "".join(str(a ^ b) for a, b in zip(vec14, rgb_yb_14))
    add_c(s_plus)
    add_c(s_xor)

print(f"Total candidatos generados en Experimento 40: {len(cands)}")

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

print(f"Total decrypts en Experimento 40: {tested} | Hits: {hits}")

