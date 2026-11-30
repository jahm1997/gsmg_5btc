#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 172: Evaluación Semántica y Criptográfica Precisa de 'shabef our first hint is your last command' y 'shabef anstoo'.
Probamos:
1. 'shabef' como instrucción literal sha256():
   - sha256(first_hint + last_command)
   - sha256(last_command + anstoo)
   - sha256(anstoo) donde anstoo es Answer 2 (causality), Answer 1, Phase 3, etc.
2. Comandos de terminal OpenSSL:
   - 'openssl enc -d -aes-256-cbc ...'
3. Cruce con las dos mitades de salph_inner (Línea 1 y Línea 2).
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

first_hints = [
    "HASHTHETEXT", "hashthetext", "hash the text",
    "followthewhiterabbit", "follow the white rabbit",
    "theseedisplanted", "Roses are White but often Red",
    "Yellow has a number and so does Blue"
]

last_commands = [
    "HASHTHETEXT", "theone", "ciaobella", "ciao bella",
    "giveitjustonesecond", "causality", "enter",
    "return to the source codes", "reinserting the prime basics"
]

answers = [
    "theseedisplanted",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "causality",
    "giveitjustonesecond",
    "theone",
    "ciaobella"
]

cands = set()

# sha256 de todas las respuestas como 'shabef anstoo'
for a in answers:
    h = hashlib.sha256(a.encode()).hexdigest()
    cands.add(h)
    cands.add(f"anstoo{a}")
    cands.add(f"{a}anstoo")
    cands.add(f"sha256({a})")

# Combinaciones de First Hint y Last Command
for fh in first_hints:
    for lc in last_commands:
        for sep in ["", " ", "_", "\n"]:
            combo = f"{fh}{sep}{lc}"
            cands.add(combo)
            cands.add(hashlib.sha256(combo.encode()).hexdigest())

# Cruce con thispassword
for c in ["ourfirsthintisyourlastcommand", "HASHTHETEXT", "causality", "theone"]:
    cands.add(f"thispassword{c}")
    cands.add(f"{c}thispassword")
    cands.add(f"thispassword {c}")

print(f"[*] Evaluando {len(cands)} candidatos de shabef / first hint / anstoo...")
hits = 0
for cand in sorted(cands):
    if test_pw(cand, f"Shabef_Test: {cand[:30]}"):
        hits += 1
        break

print(f"[+] Fin Experimento 172. Probados: {len(cands)}. Hits reales: {hits}")

