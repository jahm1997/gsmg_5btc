#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 193: LA FECHA DEL PASAPORTE DE NEO (MSG 8048)
"The only date I give away is the expiry date of neo's passport" (11 Sep 2001)
Probada en todos sus formatos estandar, unida a 'thispassword', 'enter' y oráculos.
"""
import hashlib, base64
from Crypto.Cipher import AES

def evp_bytes(password: bytes, salt: bytes, md: str, key_len=32, iv_len=16):
    out = b""
    prev = b""
    while len(out) < key_len + iv_len:
        h = hashlib.new(md)
        if prev:
            h.update(prev)
        h.update(password)
        h.update(salt)
        prev = h.digest()
        out += prev
    return out[:key_len], out[key_len:key_len + iv_len]

# Cargar oráculos
oracles = {}
for name, fname in [
    ('salph_inner', 'ct_salphaseion.txt'),
    ('p32_trailing', 'ct_p32_trailing.txt'),
    ('cosmic', 'ct_cosmic.txt'),
    ('urlblob', 'ct_urlblob.txt')
]:
    with open(f'puzzles/gsmg_5btc/{fname}') as f:
        raw = base64.b64decode(f.read().strip())
        oracles[name] = (raw[16:], raw[8:16])

candidates = set()

# Todos los formatos de la fecha de expiración del pasaporte de Neo
date_formats = [
    "11SEP01", "11 SEP 01", "11-SEP-01", "11/SEP/01",
    "11SEP2001", "11 SEP 2001", "11-SEP-2001",
    "11092001", "09112001", "20010911", "010911",
    "11/09/2001", "09/11/2001", "2001/09/11",
    "11-09-2001", "09-11-2001", "2001-09-11",
    "11.09.2001", "09.11.2001", "2001.09.11",
    "September 11, 2001", "September 11 2001", "11 September 2001",
    "september 11, 2001", "september 11 2001", "11 september 2001",
    "11sep01", "11 sep 01", "11-sep-01",
    "11sep2001", "11 sep 2001", "11-sep-2001",
    "neo", "neos passport", "neo's passport", "passport", "expiry date"
]

for d in date_formats:
    candidates.add(d)
    candidates.add(d.lower())
    candidates.add(d.upper())
    candidates.add(hashlib.sha256(d.encode()).hexdigest())

# Cruces de la fecha con thispassword, lastwordsbeforearchichoice y enter
for d in ["11SEP01", "11 SEP 01", "11092001", "20010911", "11-09-2001", "11 September 2001"]:
    for base_word in ["thispassword", "lastwordsbeforearchichoice", "matrixsumlist", "enter"]:
        candidates.add(f"{base_word}{d}")
        candidates.add(f"{d}{base_word}")
        candidates.add(f"{base_word} {d}")
        candidates.add(f"{d} {base_word}")
        candidates.add(f"{base_word}\n{d}")
        candidates.add(f"{d}\n{base_word}")
        candidates.add(hashlib.sha256(f"{base_word}{d}".encode()).hexdigest())

print(f"Total candidatos de fecha de Neo: {len(candidates)}")

hits = 0
for cand in candidates:
    pw_bytes = cand.encode('utf-8', errors='ignore')
    for oname, (ct_bytes, salt) in oracles.items():
        for md in ('md5', 'sha256'):
            try:
                key, iv = evp_bytes(pw_bytes, salt, md)
                cipher = AES.new(key, AES.MODE_CBC, iv)
                pt = cipher.decrypt(ct_bytes)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                    unpad = pt[:-pad]
                    printable_ratio = sum(1 for b in unpad if 32 <= b < 127) / max(1, len(unpad))
                    if printable_ratio >= 0.70:
                        print(f"\n[★★★ HIT VERIFICADO ★★★]")
                        print(f"Oraculo: {oname} | KDF: {md} | Password: {cand}")
                        print("Contenido descifrado:")
                        print(unpad.decode('ascii', errors='replace'))
                        hits += 1
            except Exception:
                pass

print(f"\nFin Experimento 193. Hits verificados: {hits}")

