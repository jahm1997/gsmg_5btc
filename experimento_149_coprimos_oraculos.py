#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 149: Evaluacion criptografica exhaustiva de secuencias coprimas:
1. Las 144 letras de faed en posiciones coprimas phi(570) = 144
2. Las 72 letras de dbbi en posiciones coprimas phi(91) = 72
3. Cifrado / Descifrado Beaufort y Vigenere con las claves de la fase
4. Mascaras binarias coprimas
"""
import base64, binascii, hashlib, math, os, sys
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

ORACLES = {}
for fn in ["ct_salphaseion.txt", "ct_p32_trailing.txt", "ct_cosmic.txt", "ct_urlblob.txt"]:
    path = os.path.join(BASE_DIR, fn)
    if os.path.exists(path):
        raw = open(path, "rb").read().strip()
        try: blob = base64.b64decode(raw)
        except Exception: blob = raw
        if blob.startswith(b"Salted__") and len(blob) >= 32:
            salt = blob[8:16]
            ct = blob[16:]
            ORACLES[fn] = (salt, ct)

def evp(pw_str, salt, md):
    pw = pw_str.encode("utf-8", errors="ignore")
    dg = hashlib.md5 if md == "md5" else hashlib.sha256
    dt = b""; kv = b""
    while len(kv) < 48:
        h = dg()
        if dt: h.update(dt)
        h.update(pw); h.update(salt); dt = h.digest(); kv += dt
    return kv[:32], kv[32:48]

def test_pw(pw_candidate):
    passwords = {pw_candidate}
    h = hashlib.sha256(pw_candidate.encode("utf-8", errors="ignore")).hexdigest()
    passwords.add(h)

    for pw in passwords:
        for fn, (salt, ct) in ORACLES.items():
            for md in ("sha256", "md5"):
                k, iv = evp(pw, salt, md)
                d = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
                try:
                    p = d.update(ct) + d.finalize()
                    pad = p[-1]
                    if 1 <= pad <= 16 and p[-pad:] == bytes([pad]) * pad:
                        pt = p[:-pad]
                        printable = sum(1 for b in pt if 32 <= b < 127 or b in (10, 13))
                        ratio = printable / max(1, len(pt))
                        if ratio >= 0.65:
                            print(f"\n*** ¡¡¡DESCIFRADO EXITOSO DE {fn} (KDF {md})!!! ***")
                            print(f"Password: {pw[:40]}...")
                            print(f"Plaintext: {pt.decode('utf-8', errors='replace')}")
                            return True
                        if any(pt.startswith(pfx) for pfx in [b"5", b"K", b"L"]) and ratio > 0.4:
                            print(f"\n*** CANDIDATO WIF en {fn}: {pt[:55]} ***")
                except Exception:
                    pass
    return False

import json
with open(os.path.join(BASE_DIR, "bloques_salphaseion.json")) as f:
    d = json.load(f)

dbbi = d["dbbi"]
faed = d["faed"]

# 1. 144 letras coprimas de faed
coprimes_570 = [i for i in range(1, 571) if math.gcd(i, 570) == 1]
faed_144 = "".join(faed[i - 1] for i in coprimes_570)

# 2. 72 letras coprimas de dbbi
coprimes_91 = [i for i in range(1, 92) if math.gcd(i, 91) == 1]
dbbi_72 = "".join(dbbi[i - 1] for i in coprimes_91)

# Candidatos:
cands = [
    faed_144,
    dbbi_72,
    faed_144[:64],
    faed_144[-64:],
    dbbi_72[:64],
    # Formato decimal a hex
    "".join(str(ord(c) - ord('a') + 1) for c in faed_144[:30]),
    "".join(str(ord(c) - ord('a') + 1) for c in dbbi_72[:30]),
]

# Probar
hits = 0
for c in cands:
    if test_pw(c):
        hits += 1

print(f"Experimento 149 terminado: {len(cands)} candidatos directos probados.")

