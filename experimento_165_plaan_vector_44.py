#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 165: La Secuencia 16, 12, 1, 1, 14 (Suma = 44, Vector (4, 4)) y el Acrónimo PLAAN / PLAN.
Las diferencias de espiral entre los 5 pares de amarillo y azul desplazados por (4, 4) son:
  [128, 96, 8, 8, 112] / 8 = [16, 12, 1, 1, 14]
  - Suma = 44 (¡Exactamente el vector 4, 4!).
  - Mapeo A1Z26:
    16 = P, 12 = L, 1 = A, 1 = A, 14 = N -> 'PLAAN' o 'PLAN' (The seed is planted).
  - Como bytes o hexadecimal: 10 0c 01 01 0e
"""
import base64
import hashlib
import os
import sys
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
    "salph": load_oracle("ct_salphaseion.txt"),
    "p32": load_oracle("ct_p32_trailing.txt"),
    "cosmic": load_oracle("ct_cosmic.txt"),
    "urlblob": load_oracle("ct_urlblob.txt"),
}

B58_CHARS = set(b"123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz")

def evp(pw_str, salt, md):
    pw = pw_str.encode("utf-8", errors="ignore")
    dg = hashlib.md5 if md == "md5" else hashlib.sha256
    dt = b""; kv = b""
    while len(kv) < 48:
        h = dg()
        if dt: h.update(dt)
        h.update(pw); h.update(salt); dt = h.digest(); kv += dt
    return kv[:32], kv[32:48]

def test_pw(pw, desc=""):
    passwords = {pw}
    try:
        h = hashlib.sha256(pw.encode()).hexdigest()
        passwords.add(h)
    except: pass

    for p_cand in passwords:
        for oname, (salt, ct) in ORACLES.items():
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
                        
                        is_wif = False
                        if pt and pt[0:1] in (b"5", b"K", b"L") and len(pt) >= 51:
                            if all(c in B58_CHARS for c in pt[:51]):
                                is_wif = True

                        if ratio >= 0.70 or is_wif:
                            print(f"\n" + "="*50)
                            print(f"🎉🎉🎉 ¡¡¡HIT CONFIRMADO REAL EN {oname} ({md})!!! 🎉🎉🎉")
                            print(f"Desc: {desc}")
                            print(f"Clave: '{p_cand}'")
                            print(f"Ratio: {ratio:.2f} | Es WIF: {is_wif}")
                            print(f"Plaintext ({len(pt)} bytes): {pt[:120]}")
                            print("="*50 + "\n")
                            return True
                except: pass
    return False

bases = [
    "16121114", "16,12,1,1,14", "plaan", "PLAAN", "plan", "PLAN",
    "theplan", "theplaan", "plant", "PLANT", "planted", "PLANTED",
    "44", "fortyfour", "vector44", "shift44", "44shift",
    "100c01010e", "0x100c01010e"
]

cands = set(bases)

# Cruce con la receta cósmica H8 como ingrediente yinyang
yellowblue = "51923711131723"
matrix = "6108766549978798108108736759668"
archichoice = "theone"

for b in bases:
    for sep in ["", " "]:
        cands.add(f"{yellowblue}{sep}{matrix}{sep}{archichoice}{sep}{b}")
        cands.add(f"{b}{sep}{yellowblue}{sep}{matrix}{sep}{archichoice}")

print(f"[*] Evaluando {len(cands)} candidatos de la secuencia 16, 12, 1, 1, 14 (PLAAN)...")
hits = 0
for cand in sorted(cands):
    if test_pw(cand, f"PLAAN_Test: {cand[:30]}"):
        hits += 1
        break

print(f"[+] Fin Experimento 165. Hits reales: {hits}")

