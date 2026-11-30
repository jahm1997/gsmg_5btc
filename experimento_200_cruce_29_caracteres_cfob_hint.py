#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 200: EL CRUCE MATEMÁTICO EXACTO DE LOS 29 CARACTERES
(cfob 29 chars y ourfirsthintisyourlastcommand 29 chars)
Vigenère, Beaufort, Suma/Resta por dígitos, y hashes asociados.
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

print("Oraculos cargados correctamente.")

cfob = "cfobfdhgdobdgooiigdocdaoofidh"
hint = "ourfirsthintisyourlastcommand"

# Cadenas derivadas del cruce de 29 caracteres
cands_29 = [
    "olxwxmpnwgokywquopsokkyactiqe", # cfob - hint
    "qzfgnuzzkwowogmwcxoouwccariqk", # cfob + hint
    "mpdedolneumqcekgmlimqqcayhskw", # hint - cfob (Beaufort)
    "rarhovaalipxpsyxdypavxdomsjrl", # hint + cfob digits
    "lordcnkmdilpbsyflkhappbomgrjv", # hint - cfob digits
    # Inverso
    "olxwxmpnwgokywquopsokkyactiqe"[::-1],
    "mpdedolneumqcekgmlimqqcayhskw"[::-1],
    "lordcnkmdilpbsyflkhappbomgrjv"[::-1]
]

candidates = set()
for c in cands_29:
    candidates.add(c)
    candidates.add(hashlib.sha256(c.encode()).hexdigest())
    # Cruces con enter y thispassword
    candidates.add(f"{c}thispassword")
    candidates.add(f"thispassword{c}")
    candidates.add(f"{c}enter")

print(f"Total candidatos de cruce 29-chars: {len(candidates)}")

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

print(f"\nFin Experimento 200. Hits verificados: {hits}")

