#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 154: Asalto Frontal a ct_cosmic.txt
Batería multifilo de las 4 partes del Master Hint:
Passphrase = yellowblueprimes . matrixsumlist . lastwordsbeforearchichoice . yinyang
con yinyang derivado sistemáticamente de faed (570 letras, suma prima 3079, 95 bloques de 6 letras, hashes sha256).
"""

import base64
import hashlib
import json
import time
from Crypto.Cipher import AES

# Cargar oráculo cósmico
with open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/ct_cosmic.txt', 'rb') as f:
    raw = f.read().strip()
    if not raw.startswith(b'Salted__'):
        raw = base64.b64decode(raw)

assert raw.startswith(b'Salted__')
salt = raw[8:16]
ct = raw[16:]
print(f"Cosmic Oracle cargado: salt={salt.hex()} | CT len={len(ct)} bytes ({len(ct)//16} bloques)")

# Cargar bloques salphaseion
with open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/bloques_salphaseion.json') as f:
    bloques = json.load(f)

faed = bloques['faed'] # 570 letras
dbbi = bloques['dbbi'] # 91 letras

# Mapeo a dígitos
mapping = {chr(ord('a') + i): str(i + 1) for i in range(9)}
faed_digits_str = ''.join(mapping[c] for c in faed)
faed_digit_sum = str(sum(int(d) for d in faed_digits_str)) # "3079" (primo)

# 95 bloques de 6 letras de faed
faed_blocks_6 = [faed[i*6 : (i+1)*6] for i in range(len(faed) // 6)]

# Cargar candidatos YBP de json
with open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/candidatos_yellowblueprimes.json') as f:
    ybp_json = json.load(f)

ybp_cands = [item['valor'] for item in ybp_json]

# Candidatos adicionales YBP
extra_ybp = [
    "yellowblueprimes",
    "1143",
    "0x477",
    "72331477179103127151167191", # 11 primos de Ulam en 8k+7
    "422",                       # suma total dbbi
    "392",                       # 2 * 196 (suma dbbi sin Fila DEL)
    "60",                        # suma 12 celdas superiores dbbi
    "bgbhiehebbcg",              # 12 celdas superiores dbbi
    "272895852237",              # dígitos de 12 celdas superiores
    "529737288225",              # lectura horaria reloj
]
for y in extra_ybp:
    if y not in ybp_cands:
        ybp_cands.append(y)

# Candidatos matrixsumlist
ms_cands = [
    "6108766549978798108108736759668",
    "matrixsumlist"
]

# Candidatos lastwordsbeforearchichoice
lw_cands = [
    "ciaobellao",
    "ciaobella",
    "theone",
    "lastwordsbeforearchichoice"
]

# Candidatos yinyang derivados de faed y temáticos
yy_cands = [
    # Suma prima de dígitos de faed
    faed_digit_sum, # "3079"
    # Hashes SHA-256 de faed
    hashlib.sha256(faed.encode('utf-8')).hexdigest(), # 64 hex chars
    hashlib.sha256(faed_digits_str.encode('utf-8')).hexdigest(), # 64 hex chars
    # Bloques anatómicos especiales de faed
    "egdebh", # Bloque 64 (pata de conejo #FEFEFE)
    "iicecb", # Bloque 104 (ojo de conejo)
    "faedgg", # Primer bloque de 6 letras
    "iihic",  # Último bloque
    # Literales temáticos canónicos
    "yinyang",
    "yin yang",
    "555210",
    "210555",
    "6926",
    "2669",
    "pointtoyin",
    "salvation",
    "SalPhaseIon",
]
# Añadir todos los 95 bloques de 6 letras de faed
for b in faed_blocks_6:
    if b not in yy_cands:
        yy_cands.append(b)

print(f"Pool: {len(ybp_cands)} YBP x {len(ms_cands)} MS x {len(lw_cands)} LW x {len(yy_cands)} YY")

# Generar passphrases
passphrases = set()
separators = ["", " ", "."]

for yb in ybp_cands:
    for ms in ms_cands:
        for lw in lw_cands:
            for yy in yy_cands:
                for sep in separators:
                    p1 = f"{yb}{sep}{ms}{sep}{lw}{sep}{yy}"
                    passphrases.add(p1)

print(f"Total passphrases construidas: {len(passphrases)}")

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
    for kw in [b'5k', b'5j', b'5h', b'ky', b'kz', b'private', b'wif', b'bitcoin', b'1gsmg', b'17ucy']:
        if kw in low:
            return True
    return False

hits = []
kdfs = [('sha256', 32, 16), ('md5', 32, 16)]
total_ops = 0
start_time = time.time()

for idx, pw in enumerate(passphrases):
    pw_bytes = pw.encode('utf-8')
    pw_sha_hex = hashlib.sha256(pw_bytes).hexdigest().encode('utf-8')
    
    for candidate_bytes in [pw_bytes, pw_sha_hex]:
        for md_name, klen, ivlen in kdfs:
            total_ops += 1
            key, iv = evp_openssl(candidate_bytes, salt, md=md_name, key_len=klen, iv_len=ivlen)
            cipher = AES.new(key, AES.MODE_CBC, iv)
            pt = cipher.decrypt(ct)
            valid_pad, clean = check_pkcs7(pt)
            if valid_pad and is_meaningful(clean):
                hits.append((md_name, pw, clean))
                print(f"\n🎉🎉🎉 ¡HIT EN COSMIC! KDF={md_name} | PW={pw} | Texto={clean[:100]}")

elapsed = time.time() - start_time
print("\n" + "="*60)
print(f"RESUMEN EXPERIMENTO 154 (Asalto Frontal a cosmic con faed/yinyang):")
print(f"Tiempo total: {elapsed:.2f}s")
print(f"Total operaciones AES evaluadas: {total_ops}")
print(f"Total hits válidos encontrados: {len(hits)}")
if hits:
    for h in hits:
        print(f"HIT DETALLE: {h}")
        with open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/HIT_COSMIC_KEY.txt', 'wb') as f:
            f.write(h[2])
else:
    print("0 hits legibles encontrados.")

