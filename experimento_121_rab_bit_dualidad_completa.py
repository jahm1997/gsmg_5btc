#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 121: La Dualidad RAB <-> BIT (El Conejo Completo)
-------------------------------------------------------------
Basado en Telegram #6913: "R=18 A=1 B=2 Could also be 21 or 1812 bit".
RAB = 21 o 1812 (0x714)
BIT = 31 (2+9+20), 2920, 52 (21+31), 21311 (VIC)
Pruebas exhaustivas contra salph_inner, p32_trailing y Cosmic Duality.
"""

import os, hashlib, base64
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

def load_oracle(fn):
    p = os.path.join(BASE_DIR, fn)
    with open(p, 'r', encoding='utf-8') as f:
        return base64.b64decode(f.read().strip())

salph_ct = load_oracle("ct_salphaseion.txt")
p32_ct = load_oracle("ct_p32_trailing.txt")
cosmic_ct = load_oracle("ct_cosmic.txt")

def evp_bytes_to_key(passphrase: bytes, salt: bytes, key_len=32, iv_len=16, md="sha256"):
    digest = hashlib.sha256 if md == "sha256" else hashlib.md5
    dtmp = b""
    key_iv = b""
    while len(key_iv) < (key_len + iv_len):
        h = digest()
        if dtmp: h.update(dtmp)
        h.update(passphrase)
        h.update(salt)
        dtmp = h.digest()
        key_iv += dtmp
    return key_iv[:key_len], key_iv[key_len:key_len + iv_len]

hits = []

def try_decrypt(oracle_ct, passphrase_bytes, name=""):
    salt = oracle_ct[8:16]
    ciphertext = oracle_ct[16:]
    for md in ["sha256", "md5"]:
        key, iv = evp_bytes_to_key(passphrase_bytes, salt, 32, 16, md)
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        decryptor = cipher.decryptor()
        try:
            pt = decryptor.update(ciphertext) + decryptor.finalize()
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                valid_pt = pt[:-pad]
                printable = sum(1 for b in valid_pt if 32 <= b <= 126 or b in (10, 13))
                if printable / len(valid_pt) > 0.70:
                    msg = f"\n🎉🎉🎉 ¡¡¡BINGO HISTÓRICO EN {name} (KDF {md})!!! 🎉🎉🎉\n" \
                          f"Passphrase: {passphrase_bytes}\n" \
                          f"Texto plano ({len(valid_pt)} bytes): {valid_pt[:200]}\n"
                    print(msg)
                    hits.append(msg)
                    return True
        except Exception:
            pass
    return False

cands = set()

# 1. Combinaciones numéricas y semánticas directas de RAB + BIT
rab_terms = ["RAB", "rab", "21", "1812", "0x714", "714"]
bit_terms = ["BIT", "bit", "31", "2920", "26", "21311", "100", "sats"]

for r in rab_terms:
    for b in bit_terms:
        for sep in ["", " ", "_", "-", "+", "."]:
            cands.add(f"{r}{sep}{b}")
            cands.add(f"{b}{sep}{r}")

# 2. Las sumas e identidades
cands.add("52")           # 21 + 31
cands.add("47")           # 21 + 26
cands.add("4732")         # 1812 + 2920
cands.add("1812bit")
cands.add("1812_bit")
cands.add("21bit")
cands.add("21_bit")
cands.add("0x714bit")

# 3. La palabra completa Rabbit / Liebre / Pato
rabbit_words = [
    "rabbit", "Rabbit", "RABBIT", "white rabbit", "whiterabbit",
    "the rabbit", "therabbit", "rabbitsnest", "rabbits_nest",
    "rabbithole", "rabbit_hole", "down the rabbit hole",
    "haas", "het konijn", "witte konijn", "tibbar", "TIBBAR",
    "rab bit", "rab_bit", "rab.bit"
]
for rw in rabbit_words:
    cands.add(rw)
    cands.add(hashlib.sha256(rw.encode('utf-8')).hexdigest())

print(f"Total candidatos compilados en Exp 121: {len(cands)}")

# Probar en salph_inner y p32_trailing
tested = 0
found = False

for c in cands:
    cb = c.encode('utf-8')
    tested += 1
    if try_decrypt(salph_ct, cb, f"salph: {c}"):
        found = True; break
    if try_decrypt(p32_ct, cb, f"p32: {c}"):
        found = True; break

# Probar en Cosmic con las 3 partes fijas
if not found:
    print("Probando en Cosmic Duality...")
    ybp_cands = ["23711131723", "0xF73D92", "519"]
    msl = "6108766549978798108108736759668"
    lw_cands = ["ciaobella", "theone"]
    
    top_yy = ["rabbit", "RABBIT", "52", "1812bit", "21bit", "rab_bit", "0x714bit", "rabbitsnest"]
    for ybp in ybp_cands:
        for lw in lw_cands:
            for yy in top_yy:
                for sep in ["", " "]:
                    combo = f"{ybp}{sep}{msl}{sep}{lw}{sep}{yy}".encode('utf-8')
                    if try_decrypt(cosmic_ct, combo, f"cosmic raw {yy}"):
                        found = True; break
                    h = hashlib.sha256(combo).hexdigest().encode('ascii')
                    if try_decrypt(cosmic_ct, h, f"cosmic sha256 {yy}"):
                        found = True; break
                if found: break
            if found: break
        if found: break

print(f"Pruebas completadas: {tested}. Encontrado = {found}")

