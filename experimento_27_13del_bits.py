"""
Experimento 27: Prueba de los 13 caracteres de dbbi con el Bloque 4 (127=DEL) aplicado a nivel byte y bit
"""
import base64
import hashlib
from pathlib import Path
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = Path(__file__).resolve().parent

# Vector de 13 enteros:
# LSB: [86, 126, 120, 124, 127, 25, 10, 83, 125, 126, 87, 82, 111]
# MSB: [53, 63, 15, 31, 127, 76, 40, 101, 95, 63, 117, 37, 123]
lsb = [86, 126, 120, 124, 127, 25, 10, 83, 125, 126, 87, 82, 111]
msb = [53, 63, 15, 31, 127, 76, 40, 101, 95, 63, 117, 37, 123]

# Indice 4 es 127 (DEL).
# Si aplicamos DEL (borrar el elemento 4):
lsb_del = lsb[:4] + lsb[5:]
msb_del = msb[:4] + msb[5:]

# Si sustituimos 127 por 0 (zeroed out):
lsb_zero = lsb[:4] + [0] + lsb[5:]
msb_zero = msb[:4] + [0] + msb[5:]

# Complemento a 127 (los compuestos como 1):
lsb_comp = [127 - x for x in lsb]
msb_comp = [127 - x for x in msb]
lsb_comp_del = lsb_comp[:4] + lsb_comp[5:]
msb_comp_del = msb_comp[:4] + msb_comp[5:]

cands = {}
for name, vec in [
    ("lsb", lsb), ("msb", msb),
    ("lsb_del", lsb_del), ("msb_del", msb_del),
    ("lsb_zero", lsb_zero), ("msb_zero", msb_zero),
    ("lsb_comp", lsb_comp), ("msb_comp", msb_comp),
    ("lsb_comp_del", lsb_comp_del), ("msb_comp_del", msb_comp_del),
]:
    # Como bytes crudos
    cands[f"{name}_raw"] = bytes(vec)
    # Como lista de numeros separados por coma o juntos
    cands[f"{name}_numstr"] = "".join(map(str, vec)).encode()
    cands[f"{name}_hex"] = "".join(f"{x:02x}" for x in vec).encode()
    # Si sumamos las filas de matrixsumlist a estos 13 elementos (13 filas + 13 elementos dbbi!):
    # rows: [6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9] (14 filas)
    # Si quitamos la fila 7 (indice 7, donde esta FEFEFE o el conejo): quedan 13 filas!
    rows_14 = [6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9]
    for r_drop in (4, 7): # col 4 o row 7 de FEFEFE
        rows_13 = rows_14[:r_drop] + rows_14[r_drop+1:]
        # Sumar vec + rows_13
        v_plus = [(a + b) for a, b in zip(vec[:13], rows_13)]
        cands[f"{name}_plus_r{r_drop}_raw"] = bytes(v_plus)
        cands[f"{name}_plus_r{r_drop}_num"] = "".join(map(str, v_plus)).encode()

print(f"Generados {len(cands)} candidatos de 13 elementos.")

def load_blob(filename: str):
    b64 = "".join((BASE_DIR / filename).read_text(encoding="utf-8").split())
    raw = base64.b64decode(b64)
    return raw[8:16], raw[16:]

SALPH_SALT, SALPH_CT = load_blob("ct_salphaseion.txt")
P32_SALT, P32_CT     = load_blob("ct_p32_trailing.txt")
COS_SALT, COS_CT     = load_blob("ct_cosmic.txt")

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
    if pr >= 0.80 or b"Salted__" in pt:
        return pt
    return None

hits = 0
for lbl, pw in cands.items():
    h1 = hashlib.sha256(pw).hexdigest().encode()
    h2 = hashlib.sha256(h1).hexdigest().encode()
    for name, salt, ct in [("SALPH", SALPH_SALT, SALPH_CT), ("P32", P32_SALT, P32_CT), ("COSMIC", COS_SALT, COS_CT)]:
        for p in (pw, h1, h2):
            k, iv = evp_sha256(p, salt)
            res = check_dec(k, iv, ct)
            if res:
                hits += 1
                print(f"[¡¡¡HIT EN {name}!!!] ({lbl}): {res}")

print(f"Fin prueba Experimento 27. Total hits: {hits}")

