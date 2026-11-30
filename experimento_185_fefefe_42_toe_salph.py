#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 185: LA PATA DE CONEJO (#FEFEFE = 101010 = 42) Y THEORY OF EVERYTHING
Descubrimiento matemático clave:
- fefefe = 101 010 en binario es EXACTAMENTE el número decimal 42 (32 + 8 + 2 = 42).
- Mensaje #8385 del creador: textualmente '42'.
- Mensaje #8354 del creador: 'Focussing on the theory of everything is also still a valid path'.
- 42 es la respuesta a 'Life, the Universe and Everything' (ToE).
- Tile 164 (#FEFEFE, pata del conejo): coordenadas (7,4), índice 164 en espiral, 64 en col-major.
- Ojo del conejo: 104 (matrixsumlist). Resta: 104 - 64 = 40 (enter).
Probado contra salph_inner, p32_trailing, cosmic, urlblob bajo MD5 y SHA256 EVP, y claves directas.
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
    pw = pw.encode('utf-8', errors='ignore') if isinstance(pw, str) else pw
    dg = hashlib.md5 if md == "md5" else hashlib.sha256
    dt = b""; kv = b""
    while len(kv) < klen + ivlen:
        h = dg()
        if dt: h.update(dt)
        h.update(pw); h.update(salt); dt = h.digest(); kv += dt
    return kv[:klen], kv[klen:klen+ivlen]

def sha256_hex(s):
    if isinstance(s, str): s = s.encode('utf-8', errors='ignore')
    return hashlib.sha256(s).hexdigest()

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
            print(f"    Plaintext ({len(clean)} B): {clean}")
            hits.append((tname, desc, clean))
            return True
    return False

# Palabras y valores de la pata del conejo y 42 / ToE:
toe_cands = [
    # El valor 42 y 101010
    "42", "forty-two", "fortytwo",
    "101010", "101 010", "1010102",
    "fefefe = 101 010", "fefefe is 101010",
    "fefefe = 104 = 101 010", "hundred four = 104",
    
    # Theory of everything
    "theory of everything", "theoryofeverything", "Theory of Everything",
    "the theory of everything", "thetheoryofeverything",
    "ToE", "toe", "TOE",
    
    # Tile 164 y coordenadas
    "164", "tile 164", "tile164", "Tile 164",
    "fefefe", "#fefefe", "FEFEFE", "#FEFEFE",
    "254", "254 254 254", "254,254,254",
    "(7,4)", "(8,5)", "7,4", "8,5",
    
    # La pata del conejo
    "rabbits foot", "rabbitsfoot", "the rabbits foot", "therabbitsfoot",
    "rabbit foot", "rabbitfoot", "white rabbit foot",
    "pata de conejo",
    
    # Fusión 104 - 64 = 40
    "104 64 40", "104-64=40", "104-64", "40",
    "104", "64", "enter",
    
    # Hitchhiker's
    "dont panic", "don't panic", "dontpanic",
    "the answer to life the universe and everything",
    "life the universe and everything",
]

candidates = []

for c in toe_cands:
    candidates.append((c, f"literal: {c}"))
    candidates.append((sha256_hex(c), f"sha({c})"))
    candidates.append((sha256_hex(c + "\n"), f"sha({c}+\\n)"))

# Cruce con las pistas oficiales:
hints = [
    "our first hint is your last command",
    "ourfirsthintisyourlastcommand",
    "Go back to the first puzzle piece without further ado.",
    "gobacktothefirstpuzzlepiece",
    "beware that the rabbits nest may contain a whole lot more",
    "thispassword",
    "lastwordsbeforearchichoice"
]

for h in hints:
    h_h = sha256_hex(h)
    for a in toe_cands:
        a_h = sha256_hex(a)
        candidates.append((f"{h_h}{a_h}", f"sha({h[:10]})+sha({a})"))
        candidates.append((f"{h_h}\n{a_h}", f"sha({h[:10]})+\\n+sha({a})"))
        candidates.append((f"{h_h}enter{a_h}", f"sha({h[:10]})+enter+sha({a})"))
        candidates.append((sha256_hex(f"{h}{a}"), f"sha({h[:10]}+{a})"))

print(f"Total candidatos de Experimento 185 generados: {len(candidates)}")

tested = 0
for cand, desc in candidates:
    for tname, (salt, ct) in targets.items():
        for md in ("md5", "sha256"):
            try:
                k, iv = evp(cand, salt, 32, 16, md)
                dec = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
                pt = dec.update(ct) + dec.finalize()
                check(pt, f"{desc} [{md}]", tname)
            except Exception:
                pass
    tested += 1

print(f"Pruebas completadas: {tested} candidatos x 4 oráculos x 2 KDFs")
print(f"Total de hits válidos: {len(hits)}")

