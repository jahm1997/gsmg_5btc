# -*- coding: utf-8 -*-
"""
Experimento 83: Frente 3 - La Receta Final de Cosmic Duality desde la Perspectiva Humana
Ecuacion Maestra: yellowblueprimes · matrixsumlist · lastwordsbeforearchichoice · yinyang
Con la vision humana y superficial:
- 'mis amigos': algo que tenemos cerca, que nos ayuda, que aporta para lograr algo.
- 'la primera pieza del puzzle': puzzlepiece, puzzle.png, theseedisplanted, bitcoin, freewill, rabbit, lucy.
- Dualidad Yin-Yang: Half y Better Half, las dos direcciones, purple pill, duck-rabbit.
Probado contra ct_cosmic.txt (1,328 bytes AES-256-CBC, salt 2d3f6fe06dc950e6).
"""
import base64
import hashlib
from itertools import product
from pathlib import Path
from Crypto.Cipher import AES

BASE_DIR = Path("puzzles/gsmg_5btc")
raw_cosmic = base64.b64decode((BASE_DIR / "ct_cosmic.txt").read_text().strip())
SALT = raw_cosmic[8:16]
CT = raw_cosmic[16:]

print(f"Objetivo Cosmic Duality: Salt={SALT.hex()}, CT={len(CT)} bytes (83 bloques)")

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
    for kdf_name, kdf_fn in [("md5", evp_md5), ("sha256", evp_sha256)]:
        key, iv = kdf_fn(pwb, SALT)
        pt = AES.new(key, AES.MODE_CBC, iv).decrypt(CT)
        pad = pt[-1]
        if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
            body = pt[:-pad]
            pr = sum(32 <= x < 127 or x in (9, 10, 13) for x in body) / max(1, len(body))
            if pr >= 0.65:
                print(f"\n========================================================")
                print(f"[¡¡¡¡¡VICTORIA TOTAL EN COSMIC DUALITY!!!!!]")
                print(f"KDF={kdf_name} | {label}")
                print(f"Texto Descifrado ({len(body)} bytes):")
                print(body[:300].decode("latin1", errors="replace"))
                print(f"========================================================\n")
                hits += 1

def try_all_modes(s: str, label: str):
    if not s: return
    b = s.encode("utf-8")
    h_hex = hashlib.sha256(b).hexdigest().encode("ascii")
    h_raw = hashlib.sha256(b).digest()
    h2_hex = hashlib.sha256(h_hex).hexdigest().encode("ascii")
    check_decrypt(b, f"{label}:raw")
    check_decrypt(h_hex, f"{label}:sha_hex")
    check_decrypt(h_raw, f"{label}:sha_raw")
    check_decrypt(h2_hex, f"{label}:sha2_hex")

# 1. Ingrediente 1: yellowblueprimes
YBP_LIST = [
    "BBBYBBBYBBY",
    "bbbybbbybby",
    "11101110110",
    "0x776", "776",
    "72331477179103127151167191",
    "51923711131723",
    "23711131723519",
    "yellowblueprimes",
    "71791511671917233147103127",
    "2357",
]

# 2. Ingrediente 2: matrixsumlist
MSL_LIST = [
    "6108766549978798108108736759668",
    "8108108736759668610876654997879",
    "610876654997879",
    "8108108736759668",
    "matrixsumlist",
    "6108766659978798108108737859668", # sin conejo
]

# 3. Ingrediente 3: lastwordsbeforearchichoice
LW_LIST = [
    "ciaobellao",
    "ciaobella",
    "theone",
    "lastwordsbeforearchichoice",
    "ireallyhopeyouretheoneciaobellao",
    "reinsertingtheprimebasics",
    "returntothesourcecodes",
]

# 4. Ingrediente 4: yinyang (Perspectiva Humana y Cercana)
YY_LIST = [
    # Lo que tenemos cerca, la pieza que nos ayuda:
    "puzzlepiece", "thefirstpuzzlepiece", "firstpuzzlepiece",
    "puzzle", "puzzle.png", "theseedisplanted",
    "friend", "friends", "closefriends", "hellofriend",
    "bitcoin", "btc", "holdbitcoin", "hold",
    "freewill", "free will", "jacque", "jacquefresco",
    # La Dualidad humana: Half y Better Half
    "halfandbetterhalf", "betterhalf", "half", "lucy",
    "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa",
    "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa",
    "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    # El conejo / pato y la percepcion:
    "whiterabbit", "white rabbit", "rabbit", "duck", "duckrabbit",
    "purplepill", "purple pill", "candyflipping",
    # El yin yang tradicional:
    "yinyang", "yingyang", "yin yang", "ying yang",
    "8686", "86", "172", "blackwhite", "doublethink",
    "42", "101010", "104", "fefefe",
]

print(f"Generando combinaciones de 4 partes: {len(YBP_LIST)} x {len(MSL_LIST)} x {len(LW_LIST)} x {len(YY_LIST)}...")

count = 0
for ybp in YBP_LIST:
    for msl in MSL_LIST:
        for lw in LW_LIST:
            for yy in YY_LIST:
                count += 1
                for sep in ("", " "):
                    combo = sep.join([ybp, msl, lw, yy])
                    try_all_modes(combo, "cosmic_4part")
                # Y probar si el orden empieza por yinyang (la otra mitad):
                for sep in ("", " "):
                    combo_yy_first = sep.join([yy, ybp, msl, lw])
                    try_all_modes(combo_yy_first, "cosmic_yy_first")

print(f"Total combinaciones base evaluadas: {count}")
print(f"Total contraseñas unicas probadas en Frente 3: {len(tested)} ({len(tested)*2} descifrados AES) | Hits: {hits}")

