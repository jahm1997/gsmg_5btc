"""
Experimento 32: Operador de Sumas de Matriz de dbbi y faed contra salph_inner y cosmic
dbbi (91): 7x13 o 13x7
faed (570): 19x30, 30x19, 15x38, 38x15, 10x57, 57x10, 6x95, 95x6
La suma de filas y columnas CRUZA MULTIPLOS DE 10 Y GENERA LOS CEROS '0' FALTANTES (minting zeros!).
Probamos las sumas como cadenas de digitos para ybp y yinyang:
SHA256(sum_dbbi + matrixsumlist + lastwords + sum_faed)
y probamos directamente sobre salph_inner!
"""
import base64
import hashlib
import numpy as np
from pathlib import Path
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = Path(__file__).resolve().parent

dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
faed = "faedggeedfcbdabhhggcadcfeddgfdgbgigaaedggiafaecghggcdaihehahbahigceifgbfgefgaifabifagaegeacgbbeagfggeeggafbacgfcdbeiffaafcidahgdeefghhcggaegdebhhegeghcegadfbdiagefcicggifdcgaaggfbigaicfbhecaecbceiaicebgbgiecdeggfgegaedggfiiciiififhggcgfgdcdggefcbeeigefibgibggghhfbcgifdehedfdagicdbhicgaiedaehahghhcihdghfhbiicecbiichihiiigiddgehhdfdchcbafgfbhaheagegecafehgcfggggcagfhhghbaihidiehhfdeggdgcihggggghadahigigbgecgedfcdggaccdehiicigfbffhggaeidbbeibbeiifdgfdhieeeieeecifdgdahdiggfhegfiaffiggbcbcehceabfbedbiibfbfdedeehgigfaaiggagbeiichiedifbehgbccahhbiibibbibdcbahaidhfahiihic"

d_digits = [ord(c) - ord("a") + 1 for c in dbbi]
f_digits = [ord(c) - ord("a") + 1 for c in faed]

# Cargar blobs
def load_blob(filename: str):
    b64 = "".join((BASE_DIR / filename).read_text(encoding="utf-8").split())
    raw = base64.b64decode(b64)
    return raw[8:16], raw[16:]

SALPH_SALT, SALPH_CT = load_blob("ct_salphaseion.txt")
COS_SALT,   COS_CT   = load_blob("ct_cosmic.txt")

def evp_sha256(pw: bytes, salt: bytes):
    d1 = hashlib.sha256(pw + salt).digest()
    d2 = hashlib.sha256(d1 + pw + salt).digest()
    return d1, d2[:16]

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
    if pr >= 0.70 or b"Salted__" in pt or any(w in pt.lower() for w in [b"5", b"k", b"l", b"salvat", b"ying"]):
        return pt
    return None

# Calcular sumas de matriz de dbbi
dbbi_sums = []
for r, c in [(7, 13), (13, 7)]:
    arr = np.array(d_digits).reshape((r, c))
    r_s = "".join(map(str, arr.sum(axis=1)))
    c_s = "".join(map(str, arr.sum(axis=0)))
    dbbi_sums.extend([r_s, c_s, r_s + c_s, c_s + r_s])

# Calcular sumas de matriz de faed
faed_sums = []
for r, c in [(19, 30), (30, 19), (6, 95), (95, 6), (15, 38), (38, 15), (10, 57), (57, 10)]:
    arr = np.array(f_digits).reshape((r, c))
    r_s = "".join(map(str, arr.sum(axis=1)))
    c_s = "".join(map(str, arr.sum(axis=0)))
    faed_sums.extend([r_s, c_s, r_s + c_s, c_s + r_s])

print(f"dbbi_sums: {len(dbbi_sums)}, faed_sums: {len(faed_sums)}")

# Probar contra salph_inner directamente
hits = 0
tested = 0
for s in dbbi_sums + faed_sums:
    pw = s.encode()
    h1 = hashlib.sha256(pw).hexdigest().encode()
    for p in (pw, h1):
        k, iv = evp_sha256(p, SALPH_SALT)
        tested += 1
        res = check_dec(k, iv, SALPH_CT)
        if res:
            hits += 1
            print(f"[¡¡¡HIT EN SALPH_INNER!!!]: {res}")

print(f"Pruebas directas en salph_inner terminadas. Hits: {hits}")

# Probar receta de 4 partes en cosmic:
# ybp = d_sum (o '233147127' / 'BYYYBBBYBBB')
# msl = '6108766549978798108108736759668'
# lw  = 'lastwordsbeforearchichoice' / 'theone' / 'ciaobella'
# yy  = f_sum
msl = "6108766549978798108108736759668"
lws = ["lastwordsbeforearchichoice", "theone", "ciaobella", "ciaobellao"]
ybps = ["233147127", "BYYYBBBYBBB", "77179103151167191"] + dbbi_sums[:4]

tested_cos = 0
for yb in ybps:
    for lw in lws:
        for yy in faed_sums[:8]:
            combo = f"{yb}{msl}{lw}{yy}".encode()
            h_cos = hashlib.sha256(combo).hexdigest().encode()
            for p in (combo, h_cos):
                k, iv = evp_sha256(p, COS_SALT)
                tested_cos += 1
                res = check_dec(k, iv, COS_CT)
                if res:
                    hits += 1
                    print(f"[¡¡¡HIT EN COSMIC!!!]: {res}")

print(f"Pruebas combinadas en COSMIC terminadas ({tested_cos} combos). Hits: {hits}")

