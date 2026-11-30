#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 196: LA DUALIDAD EXACTA BLUE/YELLOW DE LA ESPIRAL Y EL RAYO DEL CONEJO
Blue: 'gsmgio/eseeisae'
Yellow: '.thdplntd', 'thdplntd'
Ray in front of rabbit: 'tldh', 'hdlt'
Cruces y hashes contra los 4 oráculos.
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

blue_word = "gsmgio/eseeisae"
yellow_word = ".thdplntd"
yellow_clean = "thdplntd"
ray_fwd = "tldh"
ray_rev = "hdlt"

base_words = [
    blue_word, yellow_word, yellow_clean,
    "eseeisae", "eseeisae" + yellow_clean,
    blue_word + yellow_word, yellow_word + blue_word,
    blue_word + yellow_clean, yellow_clean + blue_word,
    ray_fwd, ray_rev,
    f"{ray_fwd}thispassword", f"thispassword{ray_fwd}",
    f"{ray_rev}thispassword", f"thispassword{ray_rev}",
    f"{blue_word}thispassword", f"{yellow_clean}thispassword"
]

candidates = set()
for bw in base_words:
    candidates.add(bw)
    candidates.add(bw.replace("/", ""))
    candidates.add(hashlib.sha256(bw.encode()).hexdigest())

# Cruces con yinyang, matrixsumlist y enter
for bw in [blue_word, yellow_clean, ray_fwd, ray_rev, "eseeisae"]:
    for other in ["yinyang", "matrixsumlist", "enter", "thispassword"]:
        candidates.add(f"{bw}{other}")
        candidates.add(f"{other}{bw}")
        candidates.add(f"{bw} {other}")
        candidates.add(hashlib.sha256(f"{bw}{other}".encode()).hexdigest())

print(f"Total candidatos en Exp 196: {len(candidates)}")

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

print(f"\nFin Experimento 196. Hits verificados: {hits}")

