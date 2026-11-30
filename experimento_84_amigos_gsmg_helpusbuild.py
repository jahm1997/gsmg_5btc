# -*- coding: utf-8 -*-
"""
Experimento 84: 'Mis Amigos' y 'Lo que nos ayuda a construir':
- 'Globally supporting my generation' (el acrostico de GSMG confirmado por el creador en 2023)
- La declaracion del Arquitecto: 'thats what us guys at gsmg are trying to accomplish in the end please just help us build it'
- 'helpusbuildit', 'usguysatgsmg', 'buildit', 'worthhundredfourtyoftheinvestment'
- 'blockchain', 'satoshinakamoto', 'genesis', 'proofofwork', 'halving'
- La primera pieza: 'puzzle.png', 'firstpuzzlepiece', 'puzzlepiece'
Probado contra salph_inner, p32_trailing, urlblob y cosmic.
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

tested = set()
hits = 0

def check_decrypt(pwb: bytes, label: str):
    global hits
    if not pwb or pwb in tested:
        return
    tested.add(pwb)
    for bname, (salt, ct) in BLOBS.items():
        for kdf_name, kdf_fn in [("md5", evp_md5), ("sha256", evp_sha256)]:
            key, iv = kdf_fn(pwb, salt)
            pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                body = pt[:-pad]
                pr = sum(32 <= x < 127 or x in (9, 10, 13) for x in body) / max(1, len(body))
                if pr >= 0.65:
                    print(f"\n[¡¡¡HIT DETECTADO!!!] {bname} | KDF={kdf_name} | {label}")
                    print(f"Texto ({len(body)} B): {body[:120]}")
                    hits += 1

def try_all_modes(s: str, label: str):
    if not s: return
    b = s.encode("utf-8")
    h_hex = hashlib.sha256(b).hexdigest().encode("ascii")
    h_raw = hashlib.sha256(b).digest()
    check_decrypt(b, f"{label}:raw")
    check_decrypt(h_hex, f"{label}:sha_hex")
    check_decrypt(h_raw, f"{label}:sha_raw")

gsmg_phrases = [
    # El lema oficial GSMG
    "Globally supporting my generation",
    "globally supporting my generation",
    "globallysupportingmygeneration",
    "Globally Supporting My Generation",
    "GLOBALLY SUPPORTING MY GENERATION",
    "GLOBALLYSUPPORTINGMYGENERATION",
    # Lo que dice el Arquitecto sobre GSMG
    "helpusbuildit",
    "help us build it",
    "pleasejusthelpusbuildit",
    "usguysatgsmg",
    "thatswhatusguysatgsmgaretryingtoaccomplish",
    "worthhundredfourtyoftheinvestment",
    "hundredfourty",
    "hundred fourty",
    # Bitcoin y conceptos fundamentales
    "satoshinakamoto", "satoshi nakamoto", "satoshi",
    "proofofwork", "proof of work",
    "genesisblock", "genesis block", "thetimes03jan2009",
    "block209999", "halving",
    # La primera pieza
    "firstpuzzlepiece", "thefirstpuzzlepiece", "the first puzzle piece",
    "puzzlepiece", "puzzlepiece.mp3", "puzzle.png", "puzzle",
    "theseedisplanted",
    "rabbitsnest", "the rabbits nest", "therabbitsnest",
    # Amigos y ayuda
    "friends", "closefriends", "myclosefriends",
    "bestchance", "myclosefriendshavethebestchance",
    "thepuzzletalksforme", "the puzzle talks for me",
]

for p in gsmg_phrases:
    try_all_modes(p, "gsmg_friends")
    try_all_modes(p.lower(), "gsmg_friends_low")
    try_all_modes(p.upper(), "gsmg_friends_up")

# Y como 4to ingrediente en la receta Cosmic de 4 partes!
YBP = ["BBBYBBBYBBY", "0x776", "yellowblueprimes"]
MSL = ["6108766549978798108108736759668", "matrixsumlist"]
LW = ["ciaobellao", "theone", "lastwordsbeforearchichoice"]
YY_FRIENDS = [
    "globallysupportingmygeneration",
    "helpusbuildit",
    "puzzlepiece",
    "thefirstpuzzlepiece",
    "satoshinakamoto",
    "friends",
]

for y, m, l, yy in product(YBP, MSL, LW, YY_FRIENDS):
    for sep in ("", " "):
        try_all_modes(sep.join([y, m, l, yy]), "cosmic_gsmg_friends")

print(f"Total contraseñas probadas en Experimento 84: {len(tested)} ({len(tested)*8} descifrados AES) | Hits: {hits}")

