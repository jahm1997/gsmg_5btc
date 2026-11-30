#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 120: El Camino Fila 7 (Pata 7,4 -> Madriguera 7,12)
--------------------------------------------------------------
Prueba las letras, bits, palabras y transformaciones del segmento de 8 casillas
entre la pata del conejo (#FEFEFE) y el punto amarillo hacia el que mira.
Oráculos: salph_inner, p32_trailing y Cosmic (como candidato a yinyang).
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

# 1. El segmento de letras del tablero VIC (Fila 1 y Fila 2, cols 4 a 12):
# Row 1 cols 4..12: D O R A . L E T H
# Row 2 cols 4..12: M V P S . J Q Z X
cands.add("DORA.LETH")
cands.add("dora.leth")
cands.add("DORALETH")
cands.add("doraleth")
cands.add("MVPS.JQZX")
cands.add("mvps.jqzx")
cands.add("MVPSJQZX")
cands.add("mvpsjqzx")

# 2. Letras entrecruzadas Fila 1 y 2:
cands.add("DMVORPAS.LJEQTZHX")
cands.add("dmvorpas.ljeqtzhx")

# 3. El byte 0x44 = 'D' y 0x22 = '"':
cands.add("D")
cands.add("0x44")
cands.add("44")
cands.add("0x22")
cands.add("22")
cands.add("00100010")
cands.add("01000100")

# 4. Palabras humanas del segmento (la mirada hacia la madriguera):
words = [
    "doraleth", "dorothyleth", "dorothy", "followthepath",
    "pathfrompawtohole", "pawtohole", "pawtothenest",
    "frompawtonest", "frompawtohole", "eightsteps",
    "8steps", "eightstepsaway", "8stepseast",
    "righteight", "east8", "8east",
]
for w in words:
    cands.add(w)
    cands.add(w.upper())
    cands.add(hashlib.sha256(w.encode('utf-8')).hexdigest())

print(f"Total candidatos para Exp 120: {len(cands)}")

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

# Probar candidatos principales como 'yinyang' en Cosmic
if not found:
    print("Probando en Cosmic con la receta de 4 partes...")
    ybp = "23711131723"
    msl = "6108766549978798108108736759668"
    lw = "ciaobella"
    for yy in ["DORALETH", "doraleth", "DORA.LETH", "dora.leth", "D", "0x44", "dorothy"]:
        for sep in ["", " ", "_"]:
            combo = f"{ybp}{sep}{msl}{sep}{lw}{sep}{yy}".encode('utf-8')
            if try_decrypt(cosmic_ct, combo, f"cosmic raw {yy}"):
                found = True; break
            h = hashlib.sha256(combo).hexdigest().encode('ascii')
            if try_decrypt(cosmic_ct, h, f"cosmic sha256 {yy}"):
                found = True; break
        if found: break

print(f"Pruebas completadas: {tested}. Encontrado = {found}")

