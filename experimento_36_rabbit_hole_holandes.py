"""
Experimento 36: Hipótesis Visual del Ojo y Hocico del Conejo apuntando al Agujero (Rabbit Hole)
El usuario señalo con agudeza humana:
- El creador dijo: 'My close friends have the best chance... it is in front of your eyes'
- En puzzle.png:
  - Celda (7, 4) = #FEFEFE (RGB 254, 254, 254), el ojo/ancla.
  - El conejo esta en (6,6)-(7,7).
  - Su hocico / nariz apunta exactamente hacia la derecha (columna 8).
  - En la fila 7: Columna 4 (#FEFEFE), Columna 6 (Negro/Pata), Columna 7 (Blanco), Columna 8 (Blanco).
  - La distancia entre el ancla #FEFEFE (columna 4) y el conejo (columna 6) y el hocico (columna 8) es 2 y 4 (como 24, 2 y 4, o 42!).
Probemos contra salph_inner y cosmic las frases y offsets de esta geometria visual:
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
    # Coordenadas y relaciones del conejo con el agujero
    b"7,4", b"7,6", b"7,8", b"6,6", b"6,7", b"7,7",
    b"747678", b"787674",
    b"rabbithole", b"therabbithole", b"rabbit_hole",
    b"rabbitholemarked", b"markedrabbithole",
    b"rabbitlookingtothispoint", b"rabbitlookstothispoint",
    b"lookwhereheruns", b"lookwheretherabbitlooks",
    b"followthewhiterabbitdowntherabbithole",
    b"downtherabbithole", b"thehole", b"rabbitnest",
    # El ojo del conejo y #FEFEFE
    b"fefefe", b"254254254", b"254,254,254",
    b"theeyeoftherabbit", b"rabbiteye", b"theeye",
    b"eyeoftherabbit", b"lookingtothehole",
    # Términos neerlandeses (el creador es holandés!):
    b"konijn", b"hetkonijn", b"wittekonijn", b"hetwittekonijn", # conejo en neerlandes
    b"konijnenhol", # madriguera / rabbit hole en neerlandes
    b"volghetwittekonijn", # follow the white rabbit en neerlandes
    b"liefde", # amor
    b"vrienden", # amigos
    b"familie", # familia
    b"dekeuzeisonsteam",
]

print(f"Probando {len(cands)} candidatos de geometria visual y términos holandeses...")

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

print(f"Experimento 36 terminado. Hits: {hits}")

