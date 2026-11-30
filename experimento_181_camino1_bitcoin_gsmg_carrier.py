#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 181: CAMINO 1 (Hipótesis del Usuario)
1. Fórmulas de Bitcoin: SHA256 + RIPEMD160 (HASH160), Doble SHA256 (hash256), secp256k1.
2. Terminal web revelada en gsmg_home.html (Imágenes 1 a 4):
   - 'WARNING: carrier anomaly' / 'carrier anomaly' / 'anomaly'
   - 'Trace program: running' / 'Trace program'
   - 'SYSTEM FAILURE' / 'system failure'
   - 'The lights are off.' / 'Nine years of chaos ended. One mystery remains.'
   - 'A fully automated crypto trading bot'
   - 'GSMG.IO5BTCPUZZLECHALLENGE'
3. Cruce con los oráculos: salph_inner, p32_trailing, cosmic, urlblob.
"""

import os, sys, hashlib, base64
from gsmg_oracle import evaluar_candidato_aes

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
            targets[name] = blob

def evp(pw, salt, klen=32, ivlen=16, md="md5"):
    pw = pw.encode('utf-8') if isinstance(pw, str) else pw
    dg = hashlib.md5 if md == "md5" else hashlib.sha256
    dt = b""; kv = b""
    while len(kv) < klen + ivlen:
        h = dg()
        if dt: h.update(dt)
        h.update(pw); h.update(salt); dt = h.digest(); kv += dt
    return kv[:klen], kv[klen:klen+ivlen]

def hash160_hex(s):
    if isinstance(s, str): s = s.encode('utf-8')
    sha = hashlib.sha256(s).digest()
    r = hashlib.new('ripemd160', sha).hexdigest()
    return r

def sha256d_hex(s):
    if isinstance(s, str): s = s.encode('utf-8')
    return hashlib.sha256(hashlib.sha256(s).digest()).hexdigest()

def sha256_hex(s):
    if isinstance(s, str): s = s.encode('utf-8')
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

# Frases clave del sitio web GSMG y la animación terminal
phrases = [
    # Terminal lines (Images 3 & 4)
    "WARNING: carrier anomaly",
    "WARNING: carrier anomaly ",
    "carrier anomaly",
    "carrier",
    "anomaly",
    "Trace program: running",
    "Trace program: running ",
    "Trace program",
    "SYSTEM FAILURE",
    "system failure",
    "System Failure",
    "system-failure",
    
    # Finale page (Image 1)
    "The lights are off.",
    "The lights are off",
    "the lights are off",
    "Nine years of chaos ended. One mystery remains.",
    "Nine years of chaos ended",
    "One mystery remains.",
    "One mystery remains",
    "Follow the white rabbit",
    "follow the white rabbit",
    "Follow the white rabbit ->",
    
    # Original GSMG bot (Image 2)
    "A fully automated crypto trading bot",
    "fully automated crypto trading bot",
    "crypto trading bot",
    "trading bot",
    "GSMG",
    "gsmg",
    "gsmg.io",
    
    # Bitcoin crypto formulas (Relación doble)
    "sha256 + ripemd160",
    "sha256 ripemd160",
    "ripemd160",
    "secp256k1",
    "secp256k1 + sha256",
    "hash160",
    "hash256",
    "double sha256",
    "doublesha256",
    "ECDSA",
    "ecdsa",
    
    # Matriz rain glyphs
    "GSMG.IO5BTCPUZZLECHALLENGE",
    "GSMGIO5BTCPUZZLECHALLENGE",
]

# Respuestas y combinaciones
answers = [
    "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa",
    "yinyang",
    "thispassword",
    "matrixsumlist",
    "lastwordsbeforearchichoice",
    "rabbitsnest",
]

candidates = []

for p in phrases:
    # 1. Directo
    candidates.append((p, "literal"))
    candidates.append((sha256_hex(p), "sha256(p)"))
    candidates.append((sha256d_hex(p), "double_sha256(p)"))
    candidates.append((hash160_hex(p), "hash160(p)"))
    
    # 2. Con salto de línea
    candidates.append((sha256_hex(p + "\n"), "sha256(p+\\n)"))
    
    # 3. Cruce con answers (para estructura hint + ans)
    for a in answers:
        candidates.append((f"{sha256_hex(p)}{sha256_hex(a)}", f"sha(p)+sha(a) [{a[:8]}]"))
        candidates.append((f"{sha256_hex(p)}\n{sha256_hex(a)}", f"sha(p)+\\n+sha(a) [{a[:8]}]"))
        candidates.append((sha256_hex(f"{p}{a}"), f"sha(p+a) [{a[:8]}]"))
        candidates.append((hash160_hex(f"{p}{a}"), f"hash160(p+a) [{a[:8]}]"))

print(f"Total candidatos de Camino 1 generados: {len(candidates)}")

tested = 0
for cand, desc in candidates:
    pw_b = cand.encode('utf-8') if isinstance(cand, str) else cand
    for tname, ct_raw in targets.items():
        for md in ("md5", "sha256"):
            res = evaluar_candidato_aes(ct_raw, pw_b, md=md)
            if res and res.get("valido"):
                print(f"!!! HIT REAL (gsmg_oracle) en {tname} [{md}]! Desc: {desc} -> {res}")
                hits.append((tname, desc, res))
    tested += 1

print(f"Pruebas completadas: {tested} candidatos x 4 oráculos x 2 KDFs")
print(f"Total de hits válidos: {len(hits)}")

