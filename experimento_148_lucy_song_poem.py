#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 148: Combinaciones de Lucy, The Song (Logic / The Warning / theflowerblossoms...),
The Poem (Roses are White, Yellow and Blue numbers) contra salph_inner y cosmic.
"""
import base64, hashlib, itertools, os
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
                            print(f"\n*** ¡¡¡DESCIFRADO EXITOSO!!! ***")
                            print(f"Oracle: {fn}, md: {md}, pw: {pw[:40]}...")
                            print(f"Plaintext: {pt.decode('utf-8', errors='replace')}")
                            return True
                        if any(pt.startswith(pfx) for pfx in [b"5", b"K", b"L"]) and ratio > 0.4:
                            print(f"\n*** CANDIDATO WIF: {fn}, pt: {pt[:55]} ***")
                except Exception:
                    pass
    return False

# Componentes de Lucy y Better Half
LUCY_TERMS = [
    "lucy",
    "Lucy",
    "17ucy1",
    "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa",
    "betterhalf",
    "the better half",
    "the better half is hungry",
    "thebetterhalf",
    "half and better half",
    "halfandbetterhalf",
    "wortel", # zanahoria / raíz cuadrada en holandés
    "wortels",
    "carrot",
    "purplecarrot",
]

# Componentes de la Canción (Logic - The Warning)
SONG_TERMS = [
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "the flower blossoms through what seems to be a concrete surface",
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    "thewarning",
    "The Warning",
    "logic",
    "waynegardiner",
    "eddiemaduro",
    "strictlyrhythm",
    "innermix",
    "phasetwo",
    "phase two",
]

# Componentes del Poema (Roses are White...)
POEM_TERMS = [
    "rosesarewhitebutoftenred",
    "yellowhasanumberandsodoesblue",
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "bewarethattherabbitsnestmaycontainawholelotmore",
    "hushhush",
    "hush",
    # Numeros de amarillo y azul
    "519", # yellow primes
    "23711131723", # blue primes
    "51923711131723",
    "23711131723519",
    "yellow519blue23711131723",
    "blue23711131723yellow519",
]

# Combinar Lucy con Song
print("Probando Lucy x Song...")
tested = 0
for l in LUCY_TERMS:
    for s in SONG_TERMS:
        test_pw(l + s)
        test_pw(s + l)
        test_pw(f"{l} {s}")
        tested += 3

# Combinar Lucy con Poem
print("Probando Lucy x Poem...")
for l in LUCY_TERMS:
    for p in POEM_TERMS:
        test_pw(l + p)
        test_pw(p + l)
        test_pw(f"{l} {p}")
        tested += 3

# Combinar Song con Poem
print("Probando Song x Poem...")
for s in SONG_TERMS:
    for p in POEM_TERMS:
        test_pw(s + p)
        test_pw(p + s)
        test_pw(f"{s} {p}")
        tested += 3

# Combinar triples: Lucy + Song + Poem
print("Probando triples Lucy + Song + Poem...")
for l in ["lucy", "betterhalf", "halfandbetterhalf"]:
    for s in ["theflowerblossomsthroughwhatseemstobeaconcretesurface", "thewarning"]:
        for p in ["yellowhasanumberandsodoesblue", "gobacktothefirstpuzzlepiece", "hushhush", "51923711131723"]:
            test_pw(l + s + p)
            test_pw(l + p + s)
            test_pw(s + l + p)
            tested += 3

print(f"Bateria Lucy x Song x Poem terminada: {tested} combinaciones evaluadas.")

