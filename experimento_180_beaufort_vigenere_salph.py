#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 180: Beaufort y Vigenère sobre 'ourfirsthintisyourlastcommand' con claves del puzzle.
Fórmulas:
- Vigenère encrypt: (P + K) % 26
- Vigenère decrypt: (P - K) % 26
- Beaufort: (K - P) % 26
- Variant Beaufort: (P - K) % 26
Probado como passphrase directa (cruda, sha256, hex, lower, upper) contra salph_inner, p32_trailing, cosmic.
"""

import os, sys, hashlib, base64
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

targets = {}
for fname, name in [
    ("ct_salphaseion.txt", "salph_inner"),
    ("ct_p32_trailing.txt", "p32_trailing"),
    ("ct_cosmic.txt", "cosmic"),
    ("ct_urlblob.txt", "urlblob")
]:
    p = os.path.join(BASE_DIR, fname)
    if os.path.exists(p):
        raw = open(p, "rb").read().strip()
        try: blob = base64.b64decode(raw)
        except Exception: blob = raw
        if blob.startswith(b"Salted__"):
            targets[name] = (blob[8:16], blob[16:])

def evp(pw, salt, klen=32, ivlen=16, md="md5"):
    pw = pw.encode('utf-8') if isinstance(pw, str) else pw
    dg = hashlib.md5 if md == "md5" else hashlib.sha256
    dt = b""; kv = b""
    while len(kv) < klen + ivlen:
        h = dg()
        if dt: h.update(dt)
        h.update(pw); h.update(salt); dt = h.digest(); kv += dt
    return kv[:klen], kv[klen:klen+ivlen]

def vigenere_enc(p, k):
    p, k = p.lower(), k.lower()
    return "".join(chr((ord(c) - 97 + ord(k[i % len(k)]) - 97) % 26 + 97) for i, c in enumerate(p))

def vigenere_dec(p, k):
    p, k = p.lower(), k.lower()
    return "".join(chr((ord(c) - 97 - (ord(k[i % len(k)]) - 97)) % 26 + 97) for i, c in enumerate(p))

def beaufort(p, k):
    p, k = p.lower(), k.lower()
    return "".join(chr(((ord(k[i % len(k)]) - 97) - (ord(c) - 97)) % 26 + 97) for i, c in enumerate(p))

texts = [
    "ourfirsthintisyourlastcommand",
    "our first hint is your last command",
    "lastcommand",
    "firsthint",
    "thispassword",
    "lastwordsbeforearchichoice",
    "matrixsumlist",
    "yellowblueprimes",
    "rabbitsnest",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "causality",
    "giveitjustonesecond",
]

keys = [
    "thispassword",
    "thematrixhasyou",
    "matrixsumlist",
    "lastwordsbeforearchichoice",
    "yellowblueprimes",
    "salvation",
    "salphaseion",
    "causality",
    "hope",
    "theone",
    "ciaobella",
    "ciaobellao",
    "enter",
    "yinyang",
    "yingyang",
    "lucy",
    "betterhalf",
    "wederhelft",
    "fefefe",
]

hits = []

def check(pt, desc, tname):
    pad = pt[-1]
    if 1 <= pad <= 16 and pt[-pad:] == bytes([pad])*pad:
        clean = pt[:-pad]
        printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
        ratio = printable / len(clean) if clean else 0
        if ratio > 0.65 or (len(clean) in (51, 52) and clean[0:1] in (b"5", b"K", b"L")):
            print(f"!!! HIT REAL en {tname}! Ratio: {ratio:.1%}")
            print(f"    Desc: {desc}")
            print(f"    Plaintext: {clean}")
            hits.append((tname, desc, clean))
            return True
    return False

cands_generated = []

for t in texts:
    t_clean = "".join(c for c in t.lower() if 'a' <= c <= 'z')
    for k in keys:
        k_clean = "".join(c for c in k.lower() if 'a' <= c <= 'z')
        if not t_clean or not k_clean: continue
        
        v_enc = vigenere_enc(t_clean, k_clean)
        v_dec = vigenere_dec(t_clean, k_clean)
        b_res = beaufort(t_clean, k_clean)
        b_inv = beaufort(k_clean, t_clean) # K and P swapped
        
        for res, mode in [(v_enc, "vig_enc"), (v_dec, "vig_dec"), (b_res, "beaufort"), (b_inv, "beaufort_inv")]:
            cands_generated.append((res, f"{mode}({t[:15]}, {k})"))
            cands_generated.append((res.upper(), f"{mode}_upper({t[:15]}, {k})"))
            # Hash sha256
            h = hashlib.sha256(res.encode()).hexdigest()
            cands_generated.append((h, f"sha256({mode}({t[:15]}, {k}))"))

print(f"Total candidatos de transformación clásica generados: {len(cands_generated)}")

tested = 0
for cand, desc in cands_generated:
    for tname, (salt, ct) in targets.items():
        for md in ("md5", "sha256"):
            try:
                k, iv = evp(cand, salt, 32, 16, md)
                dec = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
                pt = dec.update(ct) + dec.finalize()
                check(pt, f"{desc} [EVP {md}]", tname)
            except Exception:
                pass
    tested += 1

print(f"Pruebas completadas: {tested} candidatos x 4 oráculos x 2 KDFs")
print(f"Total de hits válidos: {len(hits)}")

