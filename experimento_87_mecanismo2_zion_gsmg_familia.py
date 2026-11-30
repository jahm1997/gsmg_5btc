# -*- coding: utf-8 -*-
"""
Experimento 87: Mecanismo 2 - El Proyecto Real GSMG, Zion/Seion y la Familia/Amigos
Evaluacion profunda de:
1. La dualidad Matrix del Arquitecto: Alpha y Zion (La Fuente y Sion = Principio y Fin / Yin y Yang)
2. 'sal + phase + ion' -> s + alpha + seion (griego Seion = Zion = Sion)
3. Terminos del software/proyecto real GSMG: auto-trading, arbitrage, liquidity, marketmaker, platform
4. Declaracion C27: 'friends/family working together'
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

tested_str = set()
hits = 0

def check_decrypt(pwb: bytes, label: str):
    global hits
    for bname, (salt, ct) in BLOBS.items():
        for kdf_name, kdf_fn in [("md5", evp_md5), ("sha256", evp_sha256)]:
            key, iv = kdf_fn(pwb, salt)
            pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                body = pt[:-pad]
                pr = sum(32 <= x < 127 or x in (9, 10, 13) for x in body) / max(1, len(body))
                if pr >= 0.65:
                    print(f"\n[¡¡¡BINGO ENCONTRADO EN MECANISMO 2!!!] {bname} | KDF={kdf_name} | {label}")
                    print(f"Texto Descifrado ({len(body)} B): {body[:150]}")
                    hits += 1

def try_candidate(s: str, label: str):
    if not s or s in tested_str: return
    tested_str.add(s)
    b = s.encode("utf-8")
    h_hex = hashlib.sha256(b).hexdigest().encode("ascii")
    h_raw = hashlib.sha256(b).digest()
    check_decrypt(b, f"{label}:raw")
    check_decrypt(h_hex, f"{label}:sha_hex")
    check_decrypt(h_raw, f"{label}:sha_raw")

# 1. Zion / Seion / Alpha / Omega (La Dualidad del Arquitecto)
zion_pairs = [
    "alphaandomega", "alphaomega", "alpha and omega",
    "alphasion", "alphazion", "alpha and zion", "alpha and seion",
    "thesourceandzion", "sourceandzion", "source zion", "thesourcezion",
    "fromthesourcetozion", "fromalphatozion",
    "zion", "seion", "sion", "Zion", "Seion", "Sion",
    "salphaseion", "salphaseseion", "salphasezion",
    "salvationzion", "salvationseion",
    "theoneandzion", "neoandtrinity", "neoandzion",
]
for zp in zion_pairs:
    try_candidate(zp, "zion_pairs")
    try_candidate(zp.lower(), "zion_pairs_low")
    try_candidate(zp.upper(), "zion_pairs_up")

# 2. Proyecto GSMG real y trading
gsmg_real = [
    "marketmaker", "automatedmarketmaker", "amm",
    "arbitragebot", "cryptocurrencytrading", "autotrading",
    "gsmg", "gsmg.io", "gsmgio", "gsmg exchange", "gsmgplatform",
    "highfrequencytrading", "orderbook", "orderbooktrading",
    "gridtrading", "gridbot",
]
for gr in gsmg_real:
    try_candidate(gr, "gsmg_real")

# 3. La declaracion C27: Amigos y Familia trabajando juntos
friends_family = [
    "friendsandfamily", "friends and family", "familyandfriends",
    "friendsandfamilyworkingtogether", "workingtogether",
    "myfriendsandfamily", "friendsandfamilycantogettoallmydata",
    "allmydata", "closefriends", "bestchance",
]
for ff in friends_family:
    try_candidate(ff, "friends_family")

# 4. Y como 4to ingrediente (yinyang) en la receta de Cosmic!
YBP = ["BBBYBBBYBBY", "0x776", "yellowblueprimes"]
MSL = ["6108766549978798108108736759668", "matrixsumlist"]
LW = ["ciaobellao", "theone", "lastwordsbeforearchichoice"]
YY_ZION = [
    "zion", "seion", "alphazion", "sourceandzion", "fromalphatozion",
    "alphaandomega", "friendsandfamily", "workingtogether", "salphaseion"
]
for y, m, l, yy in product(YBP, MSL, LW, YY_ZION):
    for sep in ("", " "):
        try_candidate(sep.join([y, m, l, yy]), "cosmic_zion_recipe")

print(f"Total candidatos probados en Mecanismo 2 (Zion/GSMG): {len(tested_str)} ({len(tested_str)*3*8} descifrados AES) | Hits: {hits}")

