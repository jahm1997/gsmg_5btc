"""
Experimento 33: Ataque Cruzado a los 3 Oraculos Pequeños (salph_inner, p32_trailing, urlblob)
con tecnicas de Diferencias Finitas, Sumas Modulares y Coordenadas del Tablero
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

ORACLES = [
    ("salph_inner", *load_blob("ct_salphaseion.txt")),
    ("p32_trailing", *load_blob("ct_p32_trailing.txt")),
    ("urlblob", *load_blob("ct_urlblob.txt")),
]

def evp_sha256(pw: bytes, salt: bytes):
    d1 = hashlib.sha256(pw + salt).digest()
    d2 = hashlib.sha256(d1 + pw + salt).digest()
    return d1, d2[:16]

def check_pt(pt: bytes):
    pr = sum(1 for b in pt if 32 <= b <= 126 or b in (9, 10, 13)) / len(pt)
    if pr >= 0.70 or b"Salted__" in pt or any(w in pt.lower() for w in [b"salvat", b"ying", b"yang", b"bitcoin", b"half"]):
        return True
    return False

# Candidatos de alta prioridad
cands = set()

# Pistas clave:
# 1. 'rosesarewhitebutoftenred' y los colores:
# En puzzle.png: 86 Black, 86 White, 15 Blue, 9 Yellow.
cands.add(b"8686159")
cands.add(b"86 86 15 9")
cands.add(b"1598686")
cands.add(b"8686")
cands.add(b"172")

# 2. Las coordenadas geograficas y de Decentraland:
cands.add(b"-41,-17")
cands.add(b"-41-17")
cands.add(b"-41,-17,0")
cands.add(b"4117")

# 3. La frase de Mr. Robot / Matrix:
cands.add(b"mrrobot")
cands.add(b"mr.robot")
cands.add(b"elliotalderson")
cands.add(b"fsociety")

# 4. Los valores de la ecuacion de Phase 2:
# 51 52 28 N, 4 24 23 E
cands.add(b"51522842423")
cands.add(b"51.5228,4.2423")

# 5. La frase 'theoryofeverything' y '42':
cands.add(b"theoryofeverything")
cands.add(b"42")
cands.add(b"theoryofeverything42")

# 6. 'yellowblueprimes':
cands.add(b"yellowblueprimes")
cands.add(b"ybp")
cands.add(b"233147127")
cands.add(b"77179103151167191")
cands.add(b"BYYYBBBYBBB")
cands.add(b"byyybbbybbb")

# 7. La instruccion exacta 'ourfirsthintisyourlastcommand':
cands.add(b"ourfirsthintisyourlastcommand")
cands.add(b"fourfirsthintisyourlastcommand")
cands.add(b"firsthintisyourlastcommand")

# Variantes con sha256hex y sha256 raw
all_pws = list(cands)
for p in cands:
    all_pws.append(hashlib.sha256(p).hexdigest().encode())
    all_pws.append(hashlib.sha256(p).digest())

print(f"Probando {len(all_pws)} contraseñas contra los 3 oraculos...")

hits = 0
for name, salt, ct in ORACLES:
    for pw in all_pws:
        k, iv = evp_sha256(pw, salt)
        dec = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
        last = dec.update(ct[-32:]) + dec.finalize()
        pad = last[-1]
        if 1 <= pad <= 16 and last[-pad:] == bytes([pad]) * pad:
            full = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
            pt = (full.update(ct) + full.finalize())[:-pad]
            if check_pt(pt):
                hits += 1
                print(f"[¡¡¡HIT EN {name}!!!]: {pt}")

print(f"Experimento 33 terminado. Hits: {hits}")

