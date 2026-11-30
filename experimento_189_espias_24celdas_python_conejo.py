#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 189: LA CLAVE DE ESPIAS DE LAS 24 CELDAS RESALTADAS
Yellow (9 ceros) + Blue (15 unos), extracciones de 'gsmg.io/theseedisplanted',
la dualidad Python/Conejo (presa/depredador), y secuencias de espías.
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

# 1. Secuencia de espías de 24 bits
bit_str = "101111100010101110011011"
types_str = "BYBBBBBYYYBYBYBBBYYBBYBB"
inv_bits = "".join('1' if b == '0' else '0' for b in bit_str)

candidates.add(bit_str)
candidates.add(inv_bits)
candidates.add(types_str)
candidates.add(types_str.lower())
candidates.add(types_str.replace('B', '0').replace('Y', '1'))
candidates.add(types_str.replace('B', '1').replace('Y', '0'))

# Como números decimales y hexadecimales
val = int(bit_str, 2)
candidates.add(str(val))
candidates.add(hex(val)[2:])
candidates.add(hex(val)[2:].upper())

val_inv = int(inv_bits, 2)
candidates.add(str(val_inv))
candidates.add(hex(val_inv)[2:])

# Como bytes empaquetados (3 bytes exactos: 24 bits = 3 bytes!)
b24 = val.to_bytes(3, 'big')
candidates.add(b24.hex())

# 2. Las letras de 'theseedisplanted' extraídas por la máscara de espías
chars_1 = "gmg.ioeedisaned"
chars_0 = "s/thseplt"
candidates.add(chars_1)
candidates.add(chars_0)
candidates.add(chars_1 + chars_0)
candidates.add(chars_0 + chars_1)
candidates.add(chars_1.replace(".", "").replace("/", ""))
candidates.add(chars_0.replace(".", "").replace("/", ""))
candidates.add("thesplit")
candidates.add("the split")

# 3. La presa de Python / Conejo / Yin-Yang
py_rabbit = [
    "python and rabbit",
    "python rabbit",
    "rabbit python",
    "rabbit is python prey",
    "python eats rabbit",
    "the python and the rabbit",
    "the python eats the rabbit",
    "rabbit prey",
    "python prey",
    "whiterabbit python",
    "python whiterabbit",
    "the white rabbit is prey",
    "the prey of python"
]

for pr in py_rabbit:
    candidates.add(pr)
    candidates.add(pr.replace(" ", ""))
    candidates.add(hashlib.sha256(pr.encode()).hexdigest())

# 4. Hashes de las extracciones con sha256 y md5
for w in [chars_1, chars_0, "thesplit", bit_str, types_str]:
    candidates.add(hashlib.sha256(w.encode()).hexdigest())
    candidates.add(hashlib.md5(w.encode()).hexdigest())

print(f"Total candidatos de espías y Python/Conejo: {len(candidates)}")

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

print(f"\nFin Experimento 189. Hits verificados: {hits}")

