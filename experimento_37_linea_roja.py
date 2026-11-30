"""
Experimento 37: La Línea Roja (#ED1C24) de puzzle.png y 'Roses are White but often Red'
¡DESCUBRIMIENTO VISUAL HUMANO!:
El poema oficial dice:
'Roses are White but often Red.
 Yellow has a number and so does Blue.
 Go back to the first puzzle piece without further ado.'
Todos buscaban celdas rojas DENTRO del tablero 14x14 y no encontraban ninguna.
¡Pero en puzzle.png la linea roja divisoria tiene exactamente 13 pixeles de grosor (y=1047 a y=1059)
y su color exacto es RGB (237, 28, 36) -> Hex #ED1C24!
Ademas:
- y=1048 (ancho de la imagen es 1048, y la linea roja empieza en y=1047/1048!)
- Espesor = 13 pixeles (igual que los 13 bloques de dbbi y las 13 columnas!).
Probemos contra salph_inner y cosmic este hallazgo visual:
"""
import base64
import hashlib
from pathlib import Path
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = Path(__file__).resolve().parent

def load_blob(filename: str):
    b64 = "".join((BASE_DIR / filename).read_text(encoding="utf-8").split())
    raw = base64.b64decode(b64)
    return raw[8:16], raw[16:]

SALPH_SALT, SALPH_CT = load_blob("ct_salphaseion.txt")
COS_SALT, COS_CT     = load_blob("ct_cosmic.txt")

def evp_sha256(pw: bytes, salt: bytes):
    d1 = hashlib.sha256(pw + salt).digest()
    d2 = hashlib.sha256(d1 + pw + salt).digest()
    return d1, d2[:16]

def check_pt(pt: bytes):
    pr = sum(1 for b in pt if 32 <= b <= 126 or b in (9, 10, 13)) / len(pt)
    if pr >= 0.70 or b"Salted__" in pt or any(w in pt.lower() for w in [b"salvat", b"ying", b"yang"]):
        return True
    return False

cands = [
    b"ed1c24", b"#ed1c24", b"ED1C24", b"#ED1C24",
    b"237,28,36", b"2372836",
    b"red", b"redline", b"theredline",
    b"1048", b"1556", b"10481556", b"1048x1556",
    b"rosesarewhitebutoftenred1048",
    b"rosesarewhitebutoftenreded1c24",
    b"rosesarewhitebutoftenred#ed1c24",
    b"ed1c24yellowhasanumberandsodoesblue",
    b"2372836233147127",
    b"233147127ed1c24",
    # Cruce con la celda #FEFEFE (254, 254, 254) y la linea roja (237, 28, 36):
    b"fefefeed1c24",
    b"ed1c24fefefe",
    b"2542542542372836",
    b"2372836254254254",
]

print(f"Probando {len(cands)} candidatos de la Linea Roja #ED1C24...")

hits = 0
for cand in cands:
    for name, salt, ct in [("salph_inner", SALPH_SALT, SALPH_CT), ("cosmic", COS_SALT, COS_CT)]:
        for p in (cand, hashlib.sha256(cand).hexdigest().encode()):
            k, iv = evp_sha256(p, salt)
            dec = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
            last = dec.update(ct[-32:]) + dec.finalize()
            pad = last[-1]
            if 1 <= pad <= 16 and last[-pad:] == bytes([pad]) * pad:
                full = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
                pt = (full.update(ct) + full.finalize())[:-pad]
                if check_pt(pt):
                    hits += 1
                    print(f"[¡¡¡HIT EN {name}!!!] ({cand}): {pt}")

print(f"Experimento 37 terminado. Hits: {hits}")

