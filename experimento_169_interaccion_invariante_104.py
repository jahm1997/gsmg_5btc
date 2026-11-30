#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 169: Interacción Profunda del Invariante 104 (abba1, vic_104, faed_primes_104 y matrixsumlist).
Evaluación de:
- La máscara de 104 bits de abba1 (56 unos y 48 ceros) sobre los 104 dígitos VIC y las 104 letras primas de faed.
- Aritmética modular cruzada entre faed_primes_104 y vic_104 (Vigenère, Beaufort y suma).
- Descomposición 13 x 8: Modulación de los 13 bloques de 8 caracteres mediante las 13 letras de 'matrixsumlist'.
- Evaluación como passphrases en salph_inner (80B) y p32_trailing (80B).
- Inserción en la Receta Cósmica de ct_cosmic.txt (1328B).

GSMG.IO 5 BTC Puzzle - Strict Compliance
"""

import os
import sys
import json
import base64
import hashlib
from Crypto.Cipher import AES

def load_oracle(fn):
    p = os.path.join("puzzles/gsmg_5btc", fn)
    raw = open(p, "rb").read().strip()
    data = base64.b64decode(raw)
    assert data[:8] == b"Salted__"
    return data[8:16], data[16:]

salph_salt, salph_ct = load_oracle("ct_salphaseion.txt")
p32_salt, p32_ct = load_oracle("ct_p32_trailing.txt")
cosmic_salt, cosmic_ct = load_oracle("ct_cosmic.txt")

oracles_80b = {
    "salph_inner (80B)": (salph_salt, salph_ct),
    "p32_trailing (80B)": (p32_salt, p32_ct),
}

def openssl_kdf(password_bytes, salt, md="sha256", key_len=32, iv_len=16):
    d = b""
    d_i = b""
    digest_mod = hashlib.sha256 if md == "sha256" else hashlib.md5
    while len(d) < (key_len + iv_len):
        d_i = digest_mod(d_i + password_bytes + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

# 1. Los 104 bits de abba1
bits_104 = "01101101011000010111010001110010011010010111100001110011011101010110110101101100011010010111001101110100"
assert len(bits_104) == 104

# 2. Los 104 dígitos VIC de tail_64
vic_104 = "48542184917316948617451762161641404293139042994840451911473249128616481961243182734859404164511461343179"
assert len(vic_104) == 104

# 3. Las 104 letras de primos de faed
faed = json.load(open("puzzles/gsmg_5btc/bloques_salphaseion.json"))["faed"]
def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

primes_570 = [i for i in range(1, 571) if is_prime(i)]
assert len(primes_570) == 104

l104_1b = "".join(faed[p - 1] for p in primes_570)
l104_0b = "".join(faed[p] for p in primes_570 if p < len(faed))

candidates = set()

# A) Máscara de abba1 sobre faed y vic
for name, seq in [("l104_1b", l104_1b), ("l104_0b", l104_0b), ("vic_104", vic_104)]:
    ones = "".join(seq[i] for i in range(104) if bits_104[i] == '1')
    zeros = "".join(seq[i] for i in range(104) if bits_104[i] == '0')
    candidates.add(ones)
    candidates.add(zeros)
    candidates.add(f"{ones}{zeros}")
    candidates.add(f"{zeros}{ones}")
    if len(ones) >= 32:
        candidates.add(ones[:32])
        candidates.add(ones[-32:])
    if len(zeros) >= 32:
        candidates.add(zeros[:32])
        candidates.add(zeros[-32:])

# B) Operaciones cruzadas entre letras de faed y dígitos VIC
for lseq in [l104_1b, l104_0b]:
    # Vigenère resta: (letra - digito) mod 26
    v_sub = "".join(chr((ord(lseq[i]) - ord('a') - int(vic_104[i])) % 26 + ord('a')) for i in range(104))
    # Vigenère suma: (letra + digito) mod 26
    v_add = "".join(chr((ord(lseq[i]) - ord('a') + int(vic_104[i])) % 26 + ord('a')) for i in range(104))
    # Beaufort: (digito - letra) mod 26
    v_bf = "".join(chr((int(vic_104[i]) - (ord(lseq[i]) - ord('a'))) % 26 + ord('a')) for i in range(104))
    
    for s in [v_sub, v_add, v_bf]:
        candidates.add(s)
        candidates.add(s[:32])
        candidates.add(s[:64])
        candidates.add(s[32:64])
        candidates.add(s[-32:])
        candidates.add(s[-64:])
        # Enmascaradas con abba1
        candidates.add("".join(s[i] for i in range(104) if bits_104[i] == '1'))
        candidates.add("".join(s[i] for i in range(104) if bits_104[i] == '0'))

# C) Descomposición 13 x 8 con 'matrixsumlist'
msl_key = "matrixsumlist"
assert len(msl_key) == 13

for base_seq in [l104_1b, l104_0b, v_sub, v_add, v_bf]:
    res_13x8_sub = []
    res_13x8_add = []
    for chunk_idx in range(13):
        chunk = base_seq[chunk_idx*8:(chunk_idx+1)*8]
        k_char = msl_key[chunk_idx]
        k_val = ord(k_char) - ord('a')
        res_13x8_sub.append("".join(chr((ord(c) - ord('a') - k_val) % 26 + ord('a')) for c in chunk))
        res_13x8_add.append("".join(chr((ord(c) - ord('a') + k_val) % 26 + ord('a')) for c in chunk))
    s_sub = "".join(res_13x8_sub)
    s_add = "".join(res_13x8_add)
    candidates.add(s_sub)
    candidates.add(s_add)
    candidates.add(s_sub[:32])
    candidates.add(s_sub[:64])
    candidates.add(s_add[:32])
    candidates.add(s_add[:64])

# D) Cruces con thispassword y ybp (479484)
cruces = set()
for c in list(candidates):
    if len(c) in (16, 24, 32, 48, 56, 64):
        cruces.add(f"thispassword{c}")
        cruces.add(f"{c}thispassword")
        cruces.add(f"479484{c}")
        cruces.add(f"{c}479484")
candidates.update(cruces)

# E) Modos criptográficos (raw, sha256_hex, sha256_upper, md5)
final_candidates = set()
for c in candidates:
    final_candidates.add(c)
    final_candidates.add(c.lower())
    final_candidates.add(c.upper())
    b = c.encode("utf-8")
    h256 = hashlib.sha256(b).hexdigest()
    final_candidates.add(h256)
    final_candidates.add(h256.upper())
    h_md5 = hashlib.md5(b).hexdigest()
    final_candidates.add(h_md5)

print(f"Total candidatos evaluados en Exp 169: {len(final_candidates)}")

total_ops_80b = 0
hits_80b = []

for oname, (salt, ct) in oracles_80b.items():
    print(f"\n--- Probando Oráculo: {oname} ---")
    for cand in final_candidates:
        pw_bytes = cand.encode("utf-8")
        for md in ("sha256", "md5"):
            total_ops_80b += 1
            try:
                k, iv = openssl_kdf(pw_bytes, salt, md=md)
                cipher = AES.new(k, AES.MODE_CBC, iv)
                pt = cipher.decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
                    clean = pt[:-pad]
                    printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                    ratio = printable / len(clean) if clean else 0
                    if ratio >= 0.70 or len(clean) in (32, 64):
                        print(f"\n[★★★ HIT CONFIRMADO EN {oname} (kdf={md}) ★★★]")
                        print(f"Password: {cand[:80]}")
                        print(f"Plaintext ({len(clean)}B, ratio={ratio:.2f}): {clean}")
                        hits_80b.append((oname, md, cand, clean))
            except Exception:
                pass

# F) Prueba en ct_cosmic.txt
print(f"\n--- Probando candidatos como 'yinyang' en Receta Cósmica ---")
msl_val = "6108766549978798108108736759668"
lwbac_val = "ciaobellao"

yinyang_sample = [c for c in candidates if len(c) in (32, 64)][:30]
cosmic_ops = 0
cosmic_hits = []

for yy in yinyang_sample:
    for ybp in ["479484", "963"]:
        for sep in ["", "_"]:
            combo = f"{ybp}{sep}{msl_val}{sep}{lwbac_val}{sep}{yy}"
            for p_cos in [combo, hashlib.sha256(combo.encode()).hexdigest()]:
                p_b = p_cos.encode("utf-8")
                for md in ("sha256", "md5"):
                    cosmic_ops += 1
                    try:
                        k, iv = openssl_kdf(p_b, cosmic_salt, md=md)
                        cipher = AES.new(k, AES.MODE_CBC, iv)
                        pt = cipher.decrypt(cosmic_ct)
                        pad = pt[-1]
                        if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
                            clean = pt[:-pad]
                            printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                            ratio = printable / len(clean) if clean else 0
                            if ratio >= 0.70:
                                print(f"\n[★★★ HIT CÓSMICO ★★★]")
                                print(f"Combo: {combo[:60]}... | KDF: {md}")
                                print(f"Plaintext ({len(clean)}B): {clean[:100]}")
                                cosmic_hits.append((md, combo, clean))
                    except Exception:
                        pass

print(f"\n==========================================")
print(f"Total operaciones 80B evaluadas en Exp 169: {total_ops_80b} | Hits: {len(hits_80b)}")
print(f"Total operaciones Cósmicas evaluadas: {cosmic_ops} | Hits: {len(cosmic_hits)}")
if not hits_80b and not cosmic_hits:
    print("Ninguna combinación del invariante 104 abrió los oráculos.")

