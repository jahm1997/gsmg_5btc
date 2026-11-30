#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 151: Las 7 Contraseñas Entrelazadas de la Cadena Canónica y los 7 Filamentos de dbbi (7x13)
"""
import base64
import hashlib
from Crypto.Cipher import AES

def evp_openssl(passphrase: bytes, salt: bytes, md='sha256', key_len=32, iv_len=16):
    d = b''; d_i = b''
    while len(d) < (key_len + iv_len):
        h = hashlib.new(md)
        if d_i: h.update(d_i)
        h.update(passphrase); h.update(salt)
        d_i = h.digest(); d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

# Cargar oráculos
targets = {}
for name, fname in [
    ('salph_inner', 'ct_salphaseion.txt'),
    ('p32_trailing', 'ct_p32_trailing.txt'),
    ('cosmic', 'ct_cosmic.txt')
]:
    with open(f'puzzles/gsmg_5btc/{fname}', 'rb') as f:
        raw = base64.b64decode(f.read().strip())
        targets[name] = (raw[8:16], raw[16:])

dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
assert len(dbbi) == 91

# =========================================================================
# VÍA A: Los 7 filamentos entrelazados de dbbi (paso 7, longitud 13 cada uno)
# =========================================================================
strands = [''.join(dbbi[i::7]) for i in range(7)]
print("7 Filamentos entrelazados de dbbi (13 chars cada uno):")
for i, s in enumerate(strands):
    print(f"  Filamento {i}: {s}")

# Primalidad de cada filamento (bits)
strands_bits = [''.join('1' if c in 'bceg' else '0' for c in s) for s in strands]
strands_nums = [int(b, 2) for b in strands_bits]
print("Valores de los 7 filamentos en bits:", strands_nums)

# =========================================================================
# VÍA B: Las 7 contraseñas históricas/canónicas confirmadas del puzzle
# =========================================================================
# 1. Fase 0: theseedisplanted (o theflowerblossomsthroughwhatseemstobeaconcretesurface)
# 2. Fase 1: jacquefresco
# 3. Fase 2: giveitjustonesecond (o heisenbergsuncertaintyprinciple)
# 4. Fase 2.5: causality
# 5. Fase 3: thematrixhasyou (o ciao bella o)
# 6. SalPhaseIon: thispassword
# 7. Cosmic: matrixsumlist (o yellowblueprimes)
pws_7 = [
    "theseedisplanted",
    "jacquefresco",
    "giveitjustonesecond",
    "causality",
    "ciaobellao",
    "thispassword",
    "matrixsumlist",
]

# Hashes de las 7 contraseñas
h_pws_7 = [hashlib.sha256(p.encode()).hexdigest() for p in pws_7]
b_pws_7 = [bytes.fromhex(h) for h in h_pws_7]

candidates = set()

# 1. Filamentos de dbbi concatenados y cruzados
for s in strands:
    candidates.add(s)
    candidates.add(hashlib.sha256(s.encode()).hexdigest())

candidates.add("".join(strands)) # reconstrucción
candidates.add(hashlib.sha256("".join(strands).encode()).hexdigest())
candidates.add("".join(str(n) for n in strands_nums))
candidates.add(hashlib.sha256("".join(str(n) for n in strands_nums).encode()).hexdigest())

# 2. Fusión XOR de las 7 contraseñas históricas
xor_7 = bytes(a ^ b ^ c ^ d ^ e ^ f ^ g for a, b, c, d, e, f, g in zip(
    b_pws_7[0], b_pws_7[1], b_pws_7[2], b_pws_7[3], b_pws_7[4], b_pws_7[5], b_pws_7[6]
))
candidates.add(xor_7.hex())
candidates.add(hashlib.sha256(xor_7.hex().encode()).hexdigest())
candidates.add(hashlib.sha256(xor_7).hexdigest())

# 3. Concatenación de las 7 contraseñas
concat_pws = "".join(pws_7)
candidates.add(concat_pws)
candidates.add(hashlib.sha256(concat_pws.encode()).hexdigest())

concat_hashes = "".join(h_pws_7)
candidates.add(concat_hashes)
candidates.add(hashlib.sha256(concat_hashes.encode()).hexdigest())

# 4. Cruces con enter y shabef
for c in [xor_7.hex(), "".join(str(n) for n in strands_nums)]:
    for kw in ["enter", "thispassword"]:
        candidates.add(f"{c}{kw}")
        candidates.add(f"{kw}{c}")
        candidates.add(hashlib.sha256(f"{c}{kw}".encode()).hexdigest())

print(f"\nTotal candidatos evaluados en Exp 151: {len(candidates)}")

hits = 0
for cand in candidates:
    pw = cand.encode('utf-8')
    for tname, (salt, ct) in targets.items():
        for md in ('sha256', 'md5'):
            try:
                k, iv = evp_openssl(pw, salt, md)
                cipher = AES.new(k, AES.MODE_CBC, iv)
                pt = cipher.decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
                    clean = pt[:-pad]
                    printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                    ratio = printable / len(clean) if clean else 0
                    if ratio >= 0.70 or len(clean) in (32, 64):
                        print(f"\n[★★★ ¡¡¡HIT CONFIRMADO EN {tname} ({md})!!! ★★★]")
                        print(f"Cand: {cand}")
                        print(f"Plaintext ({len(clean)}B, ratio={ratio:.2f}): {clean}")
                        hits += 1
            except Exception:
                pass

print(f"Experimento 151 finalizado. Total hits: {hits}")

