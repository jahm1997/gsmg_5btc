#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 152: Evaluacion de sumas y productos de yellow/blue primes:
Yellow primes: [5, 19] -> sum = 24, prod = 95
Blue primes: [2, 3, 7, 11, 13, 17, 23] -> sum = 76, prod = 133086
Suma combinada: 24 + 76 = 100
Prueba en Cosmic Duality y salph_inner.
"""
import base64, hashlib, itertools, os
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

def load_oracle(fn):
    p = os.path.join(BASE_DIR, fn)
    raw = open(p, "rb").read().strip()
    try: b = base64.b64decode(raw)
    except: b = raw
    return b[8:16], b[16:]

ORACLES = {
    "cosmic": load_oracle("ct_cosmic.txt"),
    "salph": load_oracle("ct_salphaseion.txt"),
    "p32": load_oracle("ct_p32_trailing.txt"),
}

def evp(pw_str, salt, md):
    pw = pw_str.encode("utf-8", errors="ignore")
    dg = hashlib.md5 if md == "md5" else hashlib.sha256
    dt = b""; kv = b""
    while len(kv) < 48:
        h = dg()
        if dt: h.update(dt)
        h.update(pw); h.update(salt); dt = h.digest(); kv += dt
    return kv[:32], kv[32:48]

def test_pw(pw, oracle_name="cosmic"):
    salt, ct = ORACLES[oracle_name]
    passwords = {pw}
    h = hashlib.sha256(pw.encode()).hexdigest()
    passwords.add(h)

    for p_cand in passwords:
        for md in ("sha256", "md5"):
            k, iv = evp(p_cand, salt, md)
            d = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
            try:
                p = d.update(ct) + d.finalize()
                pad = p[-1]
                if 1 <= pad <= 16 and p[-pad:] == bytes([pad]) * pad:
                    pt = p[:-pad]
                    printable = sum(1 for b in pt if 32 <= b < 127 or b in (10, 13))
                    ratio = printable / max(1, len(pt))
                    if ratio >= 0.65:
                        print(f"\n*** ¡¡¡DESCIFRADO EXITOSO EN {oracle_name} ({md})!!! ***")
                        print(f"Clave: '{p_cand}'")
                        print(f"Plaintext: {pt[:120]}")
                        return True
            except: pass
    return False

# Valores matemáticos
YBP_VALS = [
    "2476",
    "7624",
    "24,76",
    "76,24",
    "24 76",
    "76 24",
    "100",
    "24",
    "76",
    "95133086",
    "13308695",
    "519",
    "23711131723",
    "51923711131723",
    "23711131723519",
]

MSL_VALS = ["6108766549978798108108736759668", "matrixsumlist"]
LAST_VALS = ["theone", "ciaobella", "lastwordsbeforearchichoice"]
YY_VALS = ["yinyang", "yingyang", "halfandbetterhalf", "betterhalf", "lucy"]

tested = 0
hits = 0
for ybp in YBP_VALS:
    for msl in MSL_VALS:
        for lw in LAST_VALS:
            for yy in YY_VALS:
                if test_pw(ybp + msl + lw + yy, "cosmic"): hits += 1; break
                if test_pw(f"{ybp} {msl} {lw} {yy}", "cosmic"): hits += 1; break
                tested += 2
            if hits > 0: break
        if hits > 0: break
    if hits > 0: break

print(f"Experimento 152 terminado: {tested} combinaciones probadas. Hits válidos: {hits}")

