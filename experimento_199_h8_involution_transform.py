#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 199: LA TRANSFORMACIÓN DE INVOLUCIÓN DE H8
(Invertir los bits dentro de cada byte, y luego invertir el orden de los bytes)
aplicada a todos los tokens del endgame y oráculos AES.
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

def rev_byte(b):
    return int('{:08b}'.format(b)[::-1], 2)

def h8_transform(data: bytes) -> bytes:
    # 1. Reverse bits in each byte
    s1 = bytes([rev_byte(b) for b in data])
    # 2. Reverse byte order
    return s1[::-1]

tokens = [
    "thispassword",
    "matrixsumlist",
    "lastwordsbeforearchichoice",
    "selfgoodlucknever",
    "yourselfselfgoodlucknever",
    "goodlucknever",
    "yinyang",
    "ourfirsthintisyourlastcommand",
    "our first hint is your last command",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "gsmg.io/theseedisplanted",
    "theseedisplanted",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75",
    "6108766549978798108108736759668",
    "enter",
    "salvation"
]

candidates = []

for t in tokens:
    b = t.encode('utf-8')
    t_inv = h8_transform(b)
    # Probar como bytes crudos
    candidates.append((t_inv, f"H8({t[:15]})"))
    # Probar como hex
    candidates.append((t_inv.hex().encode(), f"H8_HEX({t[:15]})"))
    # Probar sha256 de los bytes transformados
    candidates.append((hashlib.sha256(t_inv).hexdigest().encode(), f"SHA_H8({t[:15]})"))
    candidates.append((hashlib.sha256(t_inv).digest(), f"SHA_H8_RAW({t[:15]})"))
    
    # También H8 transform sobre el sha256 original del token
    h_orig = hashlib.sha256(b).digest()
    h_inv = h8_transform(h_orig)
    candidates.append((h_inv, f"H8_SHA_RAW({t[:15]})"))
    candidates.append((h_inv.hex().encode(), f"H8_SHA_HEX({t[:15]})"))

print(f"Total candidatos de transformación H8: {len(candidates)}")

hits = 0
for pw_bytes, label in candidates:
    # 1. AES Directo si mide 32 bytes
    if len(pw_bytes) == 32:
        for oname, (ct, salt) in oracles.items():
            for iv in [salt + salt, bytes(16), ct[:16]]:
                try:
                    pt = AES.new(pw_bytes, AES.MODE_CBC, iv).decrypt(ct)
                    pad = pt[-1]
                    if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                        unpad = pt[:-pad]
                        printable = sum(1 for b in unpad if 32 <= b < 127) / max(1, len(unpad))
                        if printable >= 0.70:
                            print(f"\n[★★★ HIT DIRECTO 32B H8 ★★★] {oname} {label}")
                            print(unpad.decode('ascii', errors='replace'))
                            hits += 1
                except Exception:
                    pass

    # 2. EVP OpenSSL
    for oname, (ct, salt) in oracles.items():
        for md in ('md5', 'sha256'):
            try:
                k, iv = evp_bytes(pw_bytes, salt, md)
                pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                    unpad = pt[:-pad]
                    printable = sum(1 for b in unpad if 32 <= b < 127) / max(1, len(unpad))
                    if printable >= 0.70:
                        print(f"\n[★★★ HIT EVP H8 ★★★] {oname} [{md}] {label}")
                        print(unpad.decode('ascii', errors='replace'))
                        hits += 1
            except Exception:
                pass

print(f"\nFin Experimento 199. Hits verificados: {hits}")

