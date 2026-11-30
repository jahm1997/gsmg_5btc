#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 136: Convergencia de los 11 Tokens de dbbi y las 11 Letras de 'WITHOUTFURTHERADO'
"""
import itertools
import hashlib
import base64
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

# Tokens extraídos con straddles (1, 4):
tokens = ['42', '2', '9', '2', '6', '2', '8', '3', '3', '2', '5', '2', '7', '9', '8', '12', '5', '2', '5', '9', '8', '2', '5', '7', '7', '5', '7', '5', '2', '5', '2', '2', '7', '5', '8', '8', '5', '2', '8', '8', '6', '2', '12', '6', '48', '2', '5', '6', '6', '3', '42', '2', '6', '3', '3', '3', '7', '2', '6', '2', '5', '5', '7', '7', '5', '3', '2', '5', '43', '9', '2', '6', '2', '6', '6', '7', '9', '7', '2', '5', '5', '5', '12', '5']

# Frecuencias ordenadas de los 11 tokens:
token_order = ['2', '5', '6', '7', '8', '3', '9', '12', '42', '48', '43']
# Frecuencias de letras en ingles para 'WITHOUTFURTHERADO':
# Letras: E, T, O, A, I, H, R, D, U, W, F
# En WITHOUTFURTHERADO:
# T: 3, H: 2, E: 2, R: 2, O: 2, U: 2, W: 1, I: 1, F: 1, A: 1, D: 1
ado_letters = ['E', 'T', 'O', 'A', 'I', 'H', 'R', 'D', 'U', 'W', 'F']

# Ordenar las 11 letras de WITHOUTFURTHERADO por frecuencia en la frase misma:
ado_phrase = "WITHOUTFURTHERADO"
from collections import Counter
counts_ado = Counter(ado_phrase)
sorted_ado_by_phrase = [c for c, _ in counts_ado.most_common()] # T, H, E, R, O, U, W, I, F, A, D

# Ordenar por frecuencia estándar en inglés:
eng_freq_order = ['E', 'T', 'A', 'O', 'I', 'H', 'R', 'D', 'U', 'F', 'W']

# Orden alfabético:
ado_alpha = sorted(list(set(ado_phrase))) # ['A', 'D', 'E', 'F', 'H', 'I', 'O', 'R', 'T', 'U', 'W']

mappings = [
    ("eng_freq", dict(zip(token_order, eng_freq_order))),
    ("phrase_freq", dict(zip(token_order, sorted_ado_by_phrase))),
    ("alpha", dict(zip(sorted(token_order), ado_alpha))),
    ("alpha_by_tokens", dict(zip(token_order, ado_alpha))),
]

# También orden inverso
mappings.append(("eng_freq_rev", dict(zip(token_order, eng_freq_order[::-1]))))
mappings.append(("phrase_freq_rev", dict(zip(token_order, sorted_ado_by_phrase[::-1]))))
mappings.append(("alpha_rev", dict(zip(token_order, ado_alpha[::-1]))))

# Los 11 primos de la diagonal 8k+7:
diag_primes = ['7', '23', '31', '47', '71', '79', '103', '127', '151', '167', '191']
mappings.append(("diag_primes", dict(zip(token_order, diag_primes))))

# Hexadecimal (11 digitos: 0..9, a):
hex_11 = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', 'a']
mappings.append(("hex_11", dict(zip(token_order, hex_11))))

print(f"Total mapeos base generados: {len(mappings)}")

candidates = set()

for mname, mdict in mappings:
    decoded = "".join(mdict.get(t, '?') for t in tokens)
    candidates.add(decoded)
    candidates.add(decoded.lower())
    # Hash sha256
    candidates.add(hashlib.sha256(decoded.encode()).hexdigest())
    candidates.add(hashlib.sha256(decoded.lower().encode()).hexdigest())
    print(f"[{mname}] Decoded ({len(decoded)} chars): {decoded[:60]}...")

print(f"\nTotal candidatos a probar en Exp 136: {len(candidates)}")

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
                        print(f"\n[★★★ HIT EN {tname} ({md}) ★★★]")
                        print(f"Cand: {cand[:80]}")
                        print(f"Plaintext: {clean[:100]}")
                        hits += 1
            except Exception:
                pass

print(f"Experimento 136 finalizado. Total hits: {hits}")

