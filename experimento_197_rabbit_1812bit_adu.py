#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 197: LA PISTA OCULTA DE 'RABBIT' EN MSG 6913
R=18, A=1, B=2 + 'bit' -> RABBIT (1812bit)
{1},{4},{21} -> ADU
Cruces con thispassword y oráculos AES.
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

# Pista literal de MSG 6913 y 6884
p_terms = [
    "1812bit", "1812 bit", "1812",
    "18122920", # RABBIT en a1z26
    "18 1 2 2 9 20",
    "18,1,2,2,9,20",
    "ADU", "adu", "1421", "{1},{4},{21}", "{1}{4}{21}",
    "1,4,21", "1 4 21",
    "rab", "RAB", "rabbit", "RABBIT", "white rabbit", "whiterabbit",
    "follow the white rabbit", "followthewhiterabbit",
    "rabbit 1812", "rabbit1812", "1812rabbit"
]

for t in p_terms:
    candidates.add(t)
    candidates.add(hashlib.sha256(t.encode()).hexdigest())

# Cruces con thispassword, matrixsumlist y enter
for t in ["1812bit", "1812", "18122920", "adu", "rabbit", "whiterabbit"]:
    for base_word in ["thispassword", "matrixsumlist", "enter", "yinyang"]:
        candidates.add(f"{t}{base_word}")
        candidates.add(f"{base_word}{t}")
        candidates.add(f"{t} {base_word}")
        candidates.add(hashlib.sha256(f"{t}{base_word}".encode()).hexdigest())

print(f"Total candidatos en Exp 197: {len(candidates)}")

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
                        print(f"Oraculo: {oname} | KDF: {md} | Password: {cand[:60]}")
                        print("Contenido descifrado:")
                        print(unpad.decode('ascii', errors='replace'))
                        hits += 1
            except Exception:
                pass

print(f"\nFin Experimento 197. Hits verificados: {hits}")

