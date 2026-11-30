#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 142: Las 13 y 12 Sumas de Palabras de dbbi y el Invariante 392 (2 x 196 Génesis)
Conexión con {1},{4},{21} (A, D, U) y el operador shabef sobre salph_inner.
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

# 13 sumas totales de dbbi
s13_tot = [27, 30, 32, 43, 30, 44, 29, 28, 26, 37, 28, 43, 25]
# 12 sumas sin la palabra 4 (DEL / 30) -> suma 392 = 2 * 196
s12_tot = [27, 30, 32, 43, 44, 29, 28, 26, 37, 28, 43, 25]

# Sumas de primos
s13_prm = [8, 22, 14, 26, 30, 12, 4, 12, 20, 31, 15, 16, 24]
s12_prm = [8, 22, 14, 26, 12, 4, 12, 20, 31, 15, 16, 24]

candidates = set()

# 1. Candidatos numéricos como string
for seq in [s13_tot, s12_tot, s13_prm, s12_prm]:
    candidates.add("".join(str(x) for x in seq))
    candidates.add(",".join(str(x) for x in seq))
    candidates.add(" ".join(str(x) for x in seq))
    candidates.add("-".join(str(x) for x in seq))

# 2. Invariante 392 y 204
candidates.add("392")
candidates.add("204")
candidates.add("392204")
candidates.add("204392")
candidates.add("196")
candidates.add("392 204")

# 3. Conversión a letras (A=0..Z=25 o A=1..Z=26)
for seq in [s13_tot, s12_tot]:
    # Modulo 26 con 0=A
    w_0a = "".join(chr(ord('A') + (x % 26)) for x in seq)
    candidates.add(w_0a)
    candidates.add(w_0a.lower())
    
    # Modulo 26 con 1=A..26=Z
    w_1a = "".join(chr(ord('A') + ((x - 1) % 26)) for x in seq)
    candidates.add(w_1a)
    candidates.add(w_1a.lower())

for seq in [s13_prm, s12_prm]:
    w_0a = "".join(chr(ord('A') + (x % 26)) for x in seq)
    candidates.add(w_0a)
    candidates.add(w_0a.lower())
    w_1a = "".join(chr(ord('A') + ((x - 1) % 26)) for x in seq)
    candidates.add(w_1a)
    candidates.add(w_1a.lower())

# 4. Con el operador shabef (SHA-256 Before)
cands_with_sha = set(candidates)
for c in candidates:
    cands_with_sha.add(hashlib.sha256(c.encode()).hexdigest())

# 5. Cruces con enter y thispassword
for c in ["392", "204", "ADFQRCBZKBQY", "adfqrcbzkbqy"]:
    for token in ["enter", "thispassword", "ciaobellao", "yinyang"]:
        cands_with_sha.add(f"{c}{token}")
        cands_with_sha.add(f"{token}{c}")
        cands_with_sha.add(hashlib.sha256(f"{c}{token}".encode()).hexdigest())

print(f"Total candidatos evaluados en Exp 142: {len(cands_with_sha)}")

hits = 0
for cand in cands_with_sha:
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
                        print(f"\n[★★★ HIT VERIFICADO EN {tname} ({md}) ★★★]")
                        print(f"Password: {cand}")
                        print(f"Plaintext ({len(clean)}B, ratio={ratio:.2f}): {clean[:100]}")
                        hits += 1
            except Exception:
                pass

print(f"Experimento 142 finalizado. Total hits: {hits}")

