#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 182: CAMINO 2 (Zeroed Out con Números Primos) y CAMINO 3 (Pareja y Datos Personales)
CAMINO 2:
- Pista #8000: "prime numbers are required... some characters need to be zeroed out".
- Pista #32613: "I think I'll be going for ASCII 127 myself" (DEL, \x7f).
- Aplicar 'zeroed out' (sustituir por '0', borrar, o sustituir por \x7f / DEL):
  1. En gsmg.io/theseedisplanted (24 chars): 9 primos vs 15 compuestos (¡exactamente 9 amarillos y 15 azules!).
  2. En theseedisplanted (17 chars).
  3. En dbbi (91 chars): 24 primos vs 67 compuestos (¡exactamente 63 ceros / agda!).
  4. En los 121 caracteres de primos de la matriz 11x11.
CAMINO 3:
- Pista #66573: "My close friends have the best chance... NOTE: that is a hint".
- Nombres de pareja y Better Half:
  Jrk, Jork, Bogart, Lucy, 17ucy1, 1GSMG1, wederhelft, betere helft,
  Half and Better Half, Cosmic Duality de pareja, aniversarios, Rotterdam.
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

def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

candidates = []

# =========================================================================
# CAMINO 2: ZEROED OUT CON PRIMOS
# =========================================================================

# 1. Sobre gsmg.io/theseedisplanted (24 chars)
url_24 = "gsmg.io/theseedisplanted"
primes_24 = {p for p in range(1, 25) if is_prime(p)} # 9 primes: {2,3,5,7,11,13,17,19,23}

# A. Mantener solo primos (borrar compuestos)
only_primes_url = "".join(c for i, c in enumerate(url_24, 1) if i in primes_24)
# B. Mantener solo compuestos (borrar primos)
only_comp_url = "".join(c for i, c in enumerate(url_24, 1) if i not in primes_24)
# C. Poner a cero (carácter '0') los compuestos
zero_comp_url = "".join(c if i in primes_24 else '0' for i, c in enumerate(url_24, 1))
# D. Poner a cero (carácter '0') los primos
zero_prime_url = "".join(c if i not in primes_24 else '0' for i, c in enumerate(url_24, 1))
# E. Poner ASCII 127 (\x7f / DEL) en los compuestos
del_comp_url = "".join(c if i in primes_24 else '\x7f' for i, c in enumerate(url_24, 1))
# F. Poner ASCII 127 en los primos
del_prime_url = "".join(c if i not in primes_24 else '\x7f' for i, c in enumerate(url_24, 1))

camino2_strings = [
    (only_primes_url, "url_only_primes"),
    (only_comp_url, "url_only_composites"),
    (zero_comp_url, "url_zero_composites"),
    (zero_prime_url, "url_zero_primes"),
    (del_comp_url, "url_del_composites"),
    (del_prime_url, "url_del_primes"),
]

# 2. Sobre theseedisplanted (17 chars)
seed_17 = "theseedisplanted"
primes_17 = {p for p in range(1, 18) if is_prime(p)}
camino2_strings.extend([
    ("".join(c for i, c in enumerate(seed_17, 1) if i in primes_17), "seed_only_primes"),
    ("".join(c for i, c in enumerate(seed_17, 1) if i not in primes_17), "seed_only_comp"),
    ("".join(c if i in primes_17 else '0' for i, c in enumerate(seed_17, 1)), "seed_zero_comp"),
    ("".join(c if i not in primes_17 else '0' for i, c in enumerate(seed_17, 1)), "seed_zero_primes"),
])

# 3. Sobre dbbi (91 chars)
with open("puzzles/gsmg_5btc/bloques_salphaseion.json") as f:
    import json
    d = json.load(f)
dbbi = d["dbbi"]
primes_91 = {p for p in range(1, 92) if is_prime(p)}
camino2_strings.extend([
    ("".join(c for i, c in enumerate(dbbi, 1) if i in primes_91), "dbbi_only_primes (24 chars)"),
    ("".join(c for i, c in enumerate(dbbi, 1) if i not in primes_91), "dbbi_only_comp (67 chars)"),
    ("".join(c if i in primes_91 else '0' for i, c in enumerate(dbbi, 1)), "dbbi_zero_comp"),
    ("".join(c if i not in primes_91 else '0' for i, c in enumerate(dbbi, 1)), "dbbi_zero_primes"),
])

for s, desc in camino2_strings:
    candidates.append((s, desc))
    candidates.append((sha256_hex(s), f"sha256({desc})"))

# =========================================================================
# CAMINO 3: PISTA PERSONAL / PAREJA / CLOSE FRIENDS
# =========================================================================

camino3_phrases = [
    # Pareja en inglés y neerlandés
    "Jrk & Lucy", "Jrk and Lucy", "jrk and lucy", "jrk & lucy",
    "Jork & Lucy", "Jork and Lucy", "jork and lucy",
    "Jrk Bgrt & Lucy", "Jork Bogart and Lucy",
    "Jrk en Lucy", "jrk en lucy", "Jork en Lucy", "jork en lucy",
    "Lucy & Jrk", "lucy and jrk", "lucy en jrk",
    
    # Concepto Half & Better Half
    "Half & Better Half", "Half and Better Half", "half and better half",
    "half and betterhalf", "half & betterhalf",
    "De Betere Helft", "de betere helft", "debeterehelft",
    "Mijn Betere Helft", "mijn betere helft", "mijnbeterehelft",
    "Wederhelft", "wederhelft", "Mijn Wederhelft", "mijn wederhelft",
    
    # Cruce con direcciones BTC (Half = 1GSMG1, Better Half = 17ucy1)
    "1GSMG1+17ucy1", "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe+17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa",
    "GSMG + Lucy", "gsmg and lucy", "GSMG and Lucy", "gsmg & lucy",
    
    # Frases de "Close Friends"
    "close friends", "closefriends", "my close friends", "myclosefriends",
    "best chance", "bestchance",
    
    # Lugares y fechas de vida en común
    "Rotterdam", "rotterdam", "Delft", "delft",
    "SafeNet", "safenet", "Thales", "thales",
    "Lucy in the Sky with Diamonds", "lucyintheskywithdiamonds",
    "Lucy", "lucy", "LUCY",
    
    # Salvación de pareja
    "salvation for two", "salvation of lucy", "salvation of zion",
    "lucy salvation", "jrk salvation",
]

for p in camino3_phrases:
    candidates.append((p, f"camino3: {p}"))
    candidates.append((sha256_hex(p), f"sha256(camino3: {p})"))
    candidates.append((sha256_hex(p + "\n"), f"sha256(camino3: {p}+\\n)"))

# Cruces estructurados Hint + Answer con Camino 2 y Camino 3
hint_cmd = sha256_hex("our first hint is your last command")
for p in camino3_phrases[:15]:
    ans_h = sha256_hex(p)
    candidates.append((f"{hint_cmd}{ans_h}", f"hint_hex + sha({p})"))
    candidates.append((f"{hint_cmd}\n{ans_h}", f"hint_hex + \\n + sha({p})"))
    candidates.append((f"{hint_cmd}enter{ans_h}", f"hint_hex + enter + sha({p})"))

for s, desc in camino2_strings[:6]:
    ans_h = sha256_hex(s)
    candidates.append((f"{hint_cmd}{ans_h}", f"hint_hex + sha({desc})"))
    candidates.append((f"{hint_cmd}\n{ans_h}", f"hint_hex + \\n + sha({desc})"))

print(f"Total candidatos generados (Camino 2 + Camino 3): {len(candidates)}")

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

