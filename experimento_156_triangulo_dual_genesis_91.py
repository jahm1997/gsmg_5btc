#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 156: Geometría Dual del Triángulo Génesis 14x14 (T13 = 91)
Extracción de los 91 bits duales (triángulo inferior r > c, triángulo superior r < c,
antisimetría XOR de 42 bits, decodificación 7-bit ASCII de 13 caracteres, y proyecciones sobre dbbi).
Prueba exhaustiva sobre salph_inner, p32_trailing y ct_cosmic.
"""

import base64
import hashlib
import json
from Crypto.Cipher import AES

# Cargar oráculos
targets = {}
for name, fname in [
    ('salph_inner', 'ct_salphaseion.txt'),
    ('p32_trailing', 'ct_p32_trailing.txt'),
    ('cosmic', 'ct_cosmic.txt')
]:
    with open(f'c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/{fname}', 'rb') as f:
        raw = f.read().strip()
        if not raw.startswith(b'Salted__'):
            raw = base64.b64decode(raw)
        targets[name] = (raw[8:16], raw[16:])

# Cargar dbbi
with open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/bloques_salphaseion.json') as f:
    bloques = json.load(f)
dbbi = bloques['dbbi'] # 91 caracteres

matrix_str = '''
0 0 1 1 0 1 0 0 1 0 1 1 0 0
1 1 1 1 0 0 1 1 1 0 1 0 1 1
1 1 0 1 1 1 0 1 0 0 1 0 0 1
0 1 1 0 1 0 0 0 0 1 1 1 0 1
0 1 1 0 0 0 1 1 0 0 0 1 1 0
1 0 0 1 1 0 0 0 1 0 0 0 1 1
1 0 0 1 1 1 0 0 0 1 0 0 0 0
1 1 1 0 0 0 0 0 0 0 1 0 0 0
0 0 0 1 1 1 0 1 1 1 1 1 0 1
1 1 1 1 1 1 0 0 1 1 0 0 0 1
1 1 0 1 0 0 0 0 0 1 1 0 1 1
1 1 1 1 0 0 1 0 1 0 1 1 0 0
0 1 0 1 1 1 0 1 0 0 0 1 1 0
0 1 1 0 1 1 0 1 1 0 1 0 1 1
'''
rows = [[int(x) for x in line.split()] for line in matrix_str.strip().splitlines()]

# 1. Extracción de triángulos (Row-major y Col-major)
upper_row = []
for r in range(14):
    for c in range(r + 1, 14):
        upper_row.append(rows[r][c])

lower_row = []
for r in range(14):
    for c in range(r):
        lower_row.append(rows[r][c])

lower_transp = []
for r in range(14):
    for c in range(r + 1, 14):
        lower_transp.append(rows[c][r])

upper_col = []
for c in range(1, 14):
    for r in range(c):
        upper_col.append(rows[r][c])

lower_col = []
for c in range(13):
    for r in range(c + 1, 14):
        lower_col.append(rows[r][c])

# Antisimetría XOR
xor_row = [u ^ l for u, l in zip(upper_row, lower_transp)]
xor_col = [u ^ l for u, l in zip(upper_col, lower_col)]

# Función 7-bit ASCII (13 caracteres por cada 91 bits)
def bits_to_7bit_ascii(bits, msb_first=True):
    res = []
    for i in range(13):
        chunk = bits[i*7 : (i+1)*7]
        if not msb_first:
            chunk = chunk[::-1]
        val = int(''.join(str(b) for b in chunk), 2)
        res.append(chr(val))
    return ''.join(res)

# Función 8-bit ASCII (11 bytes + 3 bits sobrantes)
def bits_to_8bit_bytes(bits, pad_right=True):
    if pad_right:
        padded = bits + [0] * (96 - len(bits))
    else:
        padded = [0] * (96 - len(bits)) + bits
    b_arr = bytearray()
    for i in range(len(padded) // 8):
        chunk = padded[i*8 : (i+1)*8]
        val = int(''.join(str(b) for b in chunk), 2)
        b_arr.append(val)
    return bytes(b_arr)

# Colección de candidatos
cands = set()

bitsets = {
    'upper_row': upper_row,
    'lower_row': lower_row,
    'lower_transp': lower_transp,
    'upper_col': upper_col,
    'lower_col': lower_col,
    'xor_row': xor_row,
    'xor_col': xor_col,
}

for name, blist in bitsets.items():
    bitstr = ''.join(str(b) for b in blist)
    cands.add(bitstr)
    cands.add(hashlib.sha256(bitstr.encode('utf-8')).hexdigest())
    
    # 7-bit ASCII
    for msb in [True, False]:
        try:
            s7 = bits_to_7bit_ascii(blist, msb)
            cands.add(s7)
            cands.add(hashlib.sha256(s7.encode('utf-8')).hexdigest())
            cands.add(s7.encode('utf-8'))
        except:
            pass
            
    # 8-bit bytes
    for pr in [True, False]:
        raw_b = bits_to_8bit_bytes(blist, pr)
        cands.add(raw_b)
        cands.add(raw_b.hex())
        cands.add(hashlib.sha256(raw_b).hexdigest())

# Proyecciones sobre dbbi
mapping = {chr(ord('a') + i): i + 1 for i in range(9)}
digits = [mapping[c] for c in dbbi]

for b_name, blist in [('xor_row', xor_row), ('upper_row', upper_row), ('lower_transp', lower_transp)]:
    sub_1 = ''.join(c for c, b in zip(dbbi, blist) if b == 1)
    sub_0 = ''.join(c for c, b in zip(dbbi, blist) if b == 0)
    sum_1 = str(sum(d for d, b in zip(digits, blist) if b == 1))
    sum_0 = str(sum(d for d, b in zip(digits, blist) if b == 0))
    
    for s in [sub_1, sub_0, sum_1, sum_0]:
        if s:
            cands.add(s)
            cands.add(hashlib.sha256(s.encode('utf-8')).hexdigest())

# Candidatos combinados especiales
cands.add("42") # Respuesta a todo
cands.add("195") # Suma dbbi xor==1
cands.add("227") # Suma dbbi xor==0
cands.add("186") # Suma dbbi upper==1
cands.add("245") # Suma dbbi lower==1
cands.add("dbfbhchbbeheebbhhehabfhbefdbcegcecifgbeeae")
cands.add("bibcbegbiaeibegggebgebhfbdfcbfccgbfbegebdbbffigeb")

# Cruce especial para ct_cosmic con fórmula Master Hint
matrixsumlist = "6108766549978798108108736759668"
ciaobellao = "ciaobellao"

# Para cosmic: probar si alguno de estos 7-bit o sub-dbbi es yinyang o yellowblueprimes
cosmic_combos = set()
for c in list(cands):
    if isinstance(c, str):
        # Como yellowblueprimes
        cosmic_combos.add(f"{c}{matrixsumlist}{ciaobellao}yinyang")
        cosmic_combos.add(f"{c} {matrixsumlist} {ciaobellao} yinyang")
        # Como yinyang
        cosmic_combos.add(f"210555{matrixsumlist}{ciaobellao}{c}")
        cosmic_combos.add(f"210555 {matrixsumlist} {ciaobellao} {c}")
        cosmic_combos.add(f"bgfceabbaebhhffcci{matrixsumlist}{ciaobellao}{c}")

print(f"Total passphrases directas: {len(cands)}")
print(f"Total combos cósmicos: {len(cosmic_combos)}")

def evp_openssl(passphrase: bytes, salt: bytes, md='sha256', key_len=32, iv_len=16):
    d = b''; d_i = b''
    while len(d) < (key_len + iv_len):
        h = hashlib.new(md)
        if d_i: h.update(d_i)
        h.update(passphrase); h.update(salt)
        d_i = h.digest(); d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

def check_pkcs7(pt):
    pad = pt[-1]
    if 1 <= pad <= 16:
        if pt.endswith(bytes([pad]) * pad):
            return True, pt[:-pad]
    return False, pt

def is_meaningful(b):
    if not b: return False
    printable = sum(1 for x in b if 32 <= x <= 126 or x in (10, 13, 9))
    ratio = printable / len(b)
    if ratio >= 0.70:
        return True
    low = b.lower()
    for kw in [b'salted__', b'u2fsdgvk', b'bitcoin', b'private', b'gsmg', b'half', b'better', b'yinyang']:
        if kw in low:
            return True
    return False

hits = []
kdfs = [('sha256', 32, 16), ('md5', 32, 16)]
total_ops = 0

# Evaluar salph_inner y p32_trailing con passphrases directas
for target_name in ['salph_inner', 'p32_trailing']:
    salt, ct = targets[target_name]
    print(f"Evaluando oráculo: {target_name} ({len(ct)} bytes CT)...")
    for pw in cands:
        pw_bytes = pw if isinstance(pw, bytes) else str(pw).encode('utf-8', errors='ignore')
        for md_name, klen, ivlen in kdfs:
            total_ops += 1
            key, iv = evp_openssl(pw_bytes, salt, md=md_name, key_len=klen, iv_len=ivlen)
            cipher = AES.new(key, AES.MODE_CBC, iv)
            pt = cipher.decrypt(ct)
            valid_pad, clean = check_pkcs7(pt)
            if valid_pad and is_meaningful(clean):
                hits.append((target_name, md_name, pw, clean))
                print(f"🎉 HIT EN {target_name}! KDF={md_name} | PW={pw} | Text={clean[:60]}")

# Evaluar ct_cosmic con combos cósmicos y passphrases directas
salt_c, ct_c = targets['cosmic']
print(f"Evaluando oráculo: cosmic ({len(ct_c)} bytes CT)...")
all_cosmic_pw = list(cands) + list(cosmic_combos)
for pw in all_cosmic_pw:
    pw_bytes = pw if isinstance(pw, bytes) else str(pw).encode('utf-8', errors='ignore')
    for md_name, klen, ivlen in kdfs:
        total_ops += 1
        key, iv = evp_openssl(pw_bytes, salt_c, md=md_name, key_len=klen, iv_len=ivlen)
        cipher = AES.new(key, AES.MODE_CBC, iv)
        pt = cipher.decrypt(ct_c)
        valid_pad, clean = check_pkcs7(pt)
        if valid_pad and is_meaningful(clean):
            hits.append(('cosmic', md_name, pw, clean))
            print(f"🎉 HIT EN cosmic! KDF={md_name} | PW={pw} | Text={clean[:60]}")

print("\n" + "="*60)
print(f"RESUMEN EXPERIMENTO 156 (Triángulo Dual Génesis 14x14):")
print(f"Total operaciones AES evaluadas: {total_ops}")
print(f"Total hits válidos encontrados: {len(hits)}")
if hits:
    for h in hits:
        print(f"DETALLE HIT: {h}")
else:
    print("0 hits legibles encontrados.")

