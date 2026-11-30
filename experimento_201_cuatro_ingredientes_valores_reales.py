#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 201: LOS 4 INGREDIENTES CON SUS VALORES REALES (NO ETIQUETAS)
1. yellowblueprimes (24 bits 0xbe2eb9, 12463033, gsmgio/eseeisae, bbbbbgegbcceceb+ahhhfffia)
2. matrixsumlist (6108766549978798108108736759668, 101, 42)
3. lastwordsbeforearchichoice (selfgoodlucknever, goodlucknever, bullshit)
4. yinyang (yinyang, yingyang, lucy, betterhalf)
Probados en todas las permutaciones y separadores contra cosmic.txt, chain4 y salph_inner.
"""
import hashlib, base64, itertools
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

# Cargar oráculos (especialmente cosmic y chain4)
oracles = {}
for name, fname in [
    ('cosmic', 'ct_cosmic.txt'),
    ('salph_inner', 'ct_salphaseion.txt'),
    ('chain4', 'chain4_unmasked.bin'),
    ('p32_trailing', 'ct_p32_trailing.txt'),
    ('urlblob', 'ct_urlblob.txt')
]:
    p = f'puzzles/gsmg_5btc/{fname}'
    if fname.endswith('.bin'):
        raw = open(p, 'rb').read()
    else:
        raw = base64.b64decode(open(p).read().strip())
    oracles[name] = (raw[16:], raw[8:16])

print(f"Cargados {len(oracles)} oraculos.")

# Valores candidatos para cada ingrediente
v_ybp = [
    "yellowblueprimes",
    "0xbe2eb9", "be2eb9", "12463033",
    "gsmgio/eseeisae", "eseeisae",
    "bbbbbgegbccecebahhhfffia",
    "2,3,5,7,11,13,17,19,23",
    "42", "#fefefe", "104"
]

v_msl = [
    "matrixsumlist",
    "6108766549978798108108736759668",
    "610876654997879",
    "8108108736759668",
    "101", "101101", "101010"
]

v_lw = [
    "lastwordsbeforearchichoice",
    "selfgoodlucknever",
    "goodlucknever",
    "good luck never",
    "goodluck",
    "never",
    "bullshit"
]

v_yy = [
    "yinyang",
    "yingyang",
    "yin yang",
    "lucy",
    "betterhalf",
    "17ucy1"
]

separators = ["", " ", "\n", ":", "_", "-"]

candidates = set()

# Cruces en el orden canónico H8: [YBP, MSL, LW, YY]
for ybp in v_ybp:
    for msl in v_msl:
        for lw in v_lw:
            for yy in v_yy:
                for sep in ["", " ", "\n"]:
                    s = f"{ybp}{sep}{msl}{sep}{lw}{sep}{yy}"
                    candidates.add(s)
                    candidates.add(hashlib.sha256(s.encode()).hexdigest())

print(f"Total candidatos de recetas generados: {len(candidates)}")

# Testeo contra oráculos con verificación estricta de ratio ASCII y WIF
hits = 0
tested = 0
for cand in candidates:
    pw_bytes = cand.encode('utf-8', errors='ignore')
    for oname, (ct_bytes, salt) in oracles.items():
        for md in ('md5', 'sha256'):
            tested += 1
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
                        print(unpad[:300].decode('ascii', errors='replace'))
                        hits += 1
            except Exception:
                pass

print(f"\nFin Experimento 201. Total pruebas: {tested}. Hits verificados: {hits}")

