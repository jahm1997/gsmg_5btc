#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 203: EL YIN-YANG MATRICIAL DE LAS 91 CELDAS (TRIÁNGULOS 14x14)
1. Triángulo Superior (91), Triángulo Inferior (91), Diagonal (14) de finalGrid.
2. Simetría M[i,j] ^ M[j,i] y M[i,j] + M[j,i].
3. dbbi (91 dígitos) cruzado con agda+cfob (63+28 = 91 dígitos).
4. Deconstrucción de 'anstoo' = 'ans 2' / 'ans two' / 'ans2'.
"""
import hashlib, base64
from Crypto.Cipher import AES

def evp_bytes(password: bytes, salt: bytes, md: str, key_len=32, iv_len=16):
    out = b""; prev = b""
    while len(out) < key_len + iv_len:
        h = hashlib.new(md)
        if prev: h.update(prev)
        h.update(password); h.update(salt)
        prev = h.digest(); out += prev
    return out[:key_len], out[key_len:key_len + iv_len]

# Cargar oráculos
oracles = {}
for name, fname in [
    ('salph_inner', 'ct_salphaseion.txt'),
    ('p32_trailing', 'ct_p32_trailing.txt'),
    ('cosmic', 'ct_cosmic.txt'),
    ('chain4', 'chain4_unmasked.bin'),
    ('urlblob', 'ct_urlblob.txt')
]:
    p = f'puzzles/gsmg_5btc/{fname}'
    if fname.endswith('.bin'):
        raw = open(p, 'rb').read()
    else:
        raw = base64.b64decode(open(p).read().strip())
    oracles[name] = (raw[16:], raw[8:16])

print("Oraculos cargados correctamente.")

# La matriz 14x14 oficial (finalGrid)
grid = [
    [int(x) for x in "00110100101100"],
    [int(x) for x in "11110011101011"],
    [int(x) for x in "11011101001001"],
    [int(x) for x in "01101000011101"],
    [int(x) for x in "01100011000110"],
    [int(x) for x in "10011000100011"],
    [int(x) for x in "10011100010000"],
    [int(x) for x in "11100000001000"],
    [int(x) for x in "00011101111101"],
    [int(x) for x in "11111100110001"],
    [int(x) for x in "11010000011011"],
    [int(x) for x in "11110010101100"],
    [int(x) for x in "01011101000110"],
    [int(x) for x in "01101101101011"]
]

N = 14
# 1. Extraer Triángulo Superior (i < j), Triángulo Inferior (i > j) y Diagonal (i == j)
upper_bits = [grid[i][j] for i in range(N) for j in range(i + 1, N)]
lower_bits = [grid[i][j] for i in range(N) for j in range(0, i)]
diag_bits  = [grid[i][i] for i in range(N)]

assert len(upper_bits) == 91, f"Upper bits len: {len(upper_bits)}"
assert len(lower_bits) == 91, f"Lower bits len: {len(lower_bits)}"
assert len(diag_bits) == 14, f"Diag bits len: {len(diag_bits)}"

str_upper = "".join(map(str, upper_bits))
str_lower = "".join(map(str, lower_bits))
str_diag  = "".join(map(str, diag_bits))

# Transpuesta del triángulo inferior para alinear i,j con j,i
lower_transposed = [grid[j][i] for i in range(N) for j in range(i + 1, N)]
# XOR simétrico: M[i,j] ^ M[j,i]
xor_sym = [u ^ l for u, l in zip(upper_bits, lower_transposed)]
str_xor_sym = "".join(map(str, xor_sym))

# Suma simétrica: M[i,j] + M[j,i]
sum_sym = [u + l for u, l in zip(upper_bits, lower_transposed)]
str_sum_sym = "".join(map(str, sum_sym))

# 2. Los 91 caracteres de dbbi
dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"
digit_map = {c: str(i) for i, c in enumerate("abcdefghi", 1)}
dbbi_digits = "".join(digit_map[c] for c in dbbi)

# 3. Los 91/92 caracteres de agda + cfob
agda = "agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadedde" # 63 chars (con o=0)
cfob = "cfobfdhgdobdgooiigdocdaoofidh" # 29 chars (con o=0)
map_with_zero = {c: str(i) for i, c in enumerate("abcdefghi", 1)}
map_with_zero['o'] = '0'

agda_digits = "".join(map_with_zero[c] for c in agda)
cfob_digits = "".join(map_with_zero[c] for c in cfob)
agda_cfob_digits = agda_digits + cfob_digits # 92 digits (o 91 si quitamos el ultimo)

candidates = set()

# Vector 1: Cadenas geométricas del Yin-Yang 14x14
candidates.add(str_upper)
candidates.add(str_lower)
candidates.add(str_diag)
candidates.add(str_upper + str_lower)
candidates.add(str_lower + str_upper)
candidates.add(str_xor_sym)
candidates.add(str_sum_sym)

# Vector 2: dbbi directo, en letras y dígitos
candidates.add(dbbi)
candidates.add(dbbi_digits)
candidates.add(agda_cfob_digits)
candidates.add(agda_cfob_digits[:91]) # exact 91

# Suma y resta celda a celda entre dbbi (91) y agda_cfob (91)
d_nums = [int(x) for x in dbbi_digits]
ac_nums = [int(x) for x in agda_cfob_digits[:91]]

sum_mod10 = "".join(str((a + b) % 10) for a, b in zip(d_nums, ac_nums))
sub_mod10 = "".join(str((a - b) % 10) for a, b in zip(d_nums, ac_nums))
xor_nums  = "".join(str(a ^ b) for a, b in zip(d_nums, ac_nums))

candidates.add(sum_mod10)
candidates.add(sub_mod10)
candidates.add(xor_nums)

# Vector 3: anstoo = 'ans 2' / 'ans two' / 'ans2'
for ans_base in ["yinyang", "matrixsumlist", "thispassword", "selfgoodlucknever", "ourfirsthintisyourlastcommand", "42"]:
    for suf in ["2", " 2", "two", " two", "too", " too"]:
        candidates.add(f"{ans_base}{suf}")
        candidates.add(f"ans{suf}")
        candidates.add(f"shabef{ans_base}{suf}")

# Añadir todos los SHA-256
for c in list(candidates):
    candidates.add(hashlib.sha256(c.encode()).hexdigest())

print(f"Total candidatos en Exp 203: {len(candidates)}")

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

print(f"\nFin Experimento 203. Hits verificados: {hits}")

