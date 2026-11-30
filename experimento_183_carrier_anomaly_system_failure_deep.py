#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 183: ANOMALÍA, SYSTEM FAILURE Y LAS CELDAS CUBIERTAS DEL HTML
Investigación profunda de la terminal y animación de gsmg_home.html:
1. 'carrier anomaly', 'WARNING: carrier anomaly', 'anomaly', 'the anomaly'
2. 'SYSTEM FAILURE' y las 16 celdas cubiertas exactamente en el centro (filas 6 y 7, cols 3..10):
   - Bits cubiertos: 1110001000000001 (hex 0xe201, dec 57857)
   - Lectura inversa: 1000000001000111 (hex 0x8047, dec 32839)
   - Celdas del Nido (193..196) y Tile 164 (#FEFEFE) cubiertos bajo SYSTEM FAILURE
3. Frases de la terminal y cierre:
   - 'Trace program: running'
   - 'Nine years of chaos ended. One mystery remains.'
   - 'The lights are off.'
4. Cruces con shabef (SHA256), enter (\n), y anstoo contra los 4 oráculos.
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

# 1. Candidatos derivados de la anomalía y el fallo del sistema
anomaly_cands = [
    # Anomalía del portador
    "carrier anomaly", "carrieranomaly", "Carrier Anomaly",
    "WARNING: carrier anomaly", "WARNING: carrier anomaly ",
    "carrier", "anomaly", "the anomaly", "theanomaly",
    "the carrier anomaly", "thecarrieranomaly",
    
    # System Failure
    "SYSTEM FAILURE", "system failure", "systemfailure", "System Failure",
    "system-failure", "system_failure",
    
    # Los 16 bits cubiertos bajo SYSTEM FAILURE
    "1110001000000001", "11100010 00000001",
    "e201", "0xe201", "E201", "0xE201",
    "57857", "32839", "8047", "0x8047",
    "1000000001000111", # invertido
    
    # Las celdas tapadas: nido + pata (164)
    "164 193 194 195 196", "164193194195196",
    "tile 164 system failure",
    
    # Trace program
    "Trace program: running", "Trace program: running ",
    "Trace program", "trace program", "traceprogram",
    
    # Textos del final
    "The lights are off.", "The lights are off", "the lights are off",
    "Nine years of chaos ended. One mystery remains.",
    "Nine years of chaos ended", "nine years of chaos ended",
    "One mystery remains.", "One mystery remains", "one mystery remains",
    "One mystery remains", "onemysteryremains",
    "Nine years of chaos ended. One mystery remains",
]

# Construir combinaciones:
all_candidates = []

for c in anomaly_cands:
    all_candidates.append((c, f"literal: {c}"))
    all_candidates.append((sha256_hex(c), f"sha256({c})"))
    all_candidates.append((sha256_hex(c + "\n"), f"sha256({c}+\\n)"))

# Cruce con comandos hint:
hints = [
    "our first hint is your last command",
    "ourfirsthintisyourlastcommand",
    "Go back to the first puzzle piece without further ado.",
    "gobacktothefirstpuzzlepiece",
    "follow the white rabbit",
    "thispassword"
]

for h in hints:
    h_h = sha256_hex(h)
    for a in anomaly_cands:
        a_h = sha256_hex(a)
        all_candidates.append((f"{h_h}{a_h}", f"sha({h[:12]})+sha({a[:12]})"))
        all_candidates.append((f"{h_h}\n{a_h}", f"sha({h[:12]})+\\n+sha({a[:12]})"))
        all_candidates.append((f"{h_h}enter{a_h}", f"sha({h[:12]})+enter+sha({a[:12]})"))
        all_candidates.append((sha256_hex(f"{h}{a}"), f"sha({h[:12]}+{a[:12]})"))

print(f"Total candidatos generados: {len(all_candidates)}")

tested = 0
for cand, desc in all_candidates:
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

