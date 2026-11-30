#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 159: head_21 y tail_64 cruzados con la Dualidad Cósmica, Jastrow y las Dos Mitades.
1. División de tail_64 en 2 mitades de 32 letras (Half y Better Half).
2. Inversión / Lectura en espejo de head_21 y tail_64 (perspectiva pato vs conejo).
3. Sustitución polialfabética con las claves de Dualidad (DUCK, RABBIT, JASTROW, LUCY, GSMG).
4. Pruebas directas y como ingrediente yinyang sobre los 4 oráculos AES.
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
                        if ratio >= 0.65:
                            print(f"\n" + "="*50)
                            print(f"🎉🎉🎉 ¡¡¡DESCIFRADO EXITOSO EN {oname} ({md})!!! 🎉🎉🎉")
                            print(f"Desc: {desc}")
                            print(f"Clave: '{p_cand}'")
                            print(f"Plaintext ({len(pt)} bytes): {pt[:120]}")
                            print("="*50 + "\n")
                            return True
                except: pass
    return False

head_21 = "VOZIJBDTIQBRGVEOMZNBC"
tail_64 = "XCPKWGBNAXDGJGDUNNVMPABTAFPAAXMJYLZBUWERDNXYDESKUOBXCAMVDJLQTSGA"

half1_32 = tail_64[:32]
half2_32 = tail_64[32:]

cands = set()

# Formas directas e invertidas (espejo conejo-pato)
for s in [head_21, tail_64, half1_32, half2_32]:
    cands.add(s)
    cands.add(s.lower())
    cands.add(s[::-1])
    cands.add(s[::-1].lower())

# Combinaciones de las 2 mitades de tail_64
cands.add(half1_32 + half2_32)
cands.add(half2_32 + half1_32)
cands.add(half1_32.lower() + half2_32.lower())
cands.add(half2_32.lower() + half1_32.lower())

# Cruce de head_21 y tail_64 con tokens de la sopa
soup_tokens = ["enter", "thispassword", "ourfirsthintisyourlastcommand", "anstoo", "theone", "ciaobella"]
for t in soup_tokens:
    for h in [head_21, half1_32, half2_32]:
        cands.add(t + h)
        cands.add(h + t)
        cands.add((t + h).lower())
        cands.add((h + t).lower())

# Descifrado Vigenère / Beaufort sobre tail_64 con claves de dualidad
def vigenere_dec(ct, key):
    res = []
    kl = len(key)
    for i, c in enumerate(ct):
        p = (ord(c) - ord('A') - (ord(key[i % kl]) - ord('A'))) % 26
        res.append(chr(p + ord('A')))
    return ''.join(res)

def beaufort_dec(ct, key):
    res = []
    kl = len(key)
    for i, c in enumerate(ct):
        p = (ord(key[i % kl]) - ord('A') - (ord(c) - ord('A'))) % 26
        res.append(chr(p + ord('A')))
    return ''.join(res)

keys = ["DUCK", "RABBIT", "JASTROW", "LUCY", "GSMG", "YINYANG", "THEMATRIX", "SALVATION"]
for k in keys:
    vig = vigenere_dec(tail_64, k)
    bf = beaufort_dec(tail_64, k)
    cands.add(vig)
    cands.add(vig.lower())
    cands.add(bf)
    cands.add(bf.lower())

print(f"[*] Evaluando {len(cands)} candidatos de head_21, tail_64 y dualidad...")
tested = 0
hits = 0
for cand in sorted(cands):
    tested += 1
    if test_pw(cand, f"head_tail_dual: {cand[:30]}..."):
        hits += 1
        break

print(f"[+] Fin Experimento 159. Candidatos probados: {tested}. Hits reales: {hits}")

