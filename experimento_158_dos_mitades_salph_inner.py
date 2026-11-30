#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 158: Las Dos Mitades de salph_inner y el Esquema de Doble Clave
Línea 1 (32B CT, 2 bloques AES) flanqueada por 'shabef our first hint is your last command'
Línea 2 (48B CT, 3 bloques AES) flanqueada por 'enter' y 'shabef anstoo'
Evaluación independiente y encadenada sobre salph_inner (80B) y sub-bloques.
"""

import base64
import hashlib
from Crypto.Cipher import AES

# Cargar datos Base64 de las dos líneas
line1_b64 = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9z"
line2_b64 = "QvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ"

# Raw de ambas líneas
b1_raw = base64.b64decode(line1_b64) # 48 bytes
b2_raw = base64.b64decode(line2_b64) # 48 bytes

salt1 = b1_raw[8:16] # 3ab585348552415d
ct1 = b1_raw[16:]   # 32 bytes (2 bloques AES)
ct2 = b2_raw        # 48 bytes (3 bloques AES)

# Blob completo concatenado
blob_full = base64.b64decode(line1_b64 + line2_b64) # 96 bytes
salt_full = blob_full[8:16]
ct_full = blob_full[16:] # 80 bytes (5 bloques AES)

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
    for kw in [b'salted__', b'u2fsdgvk', b'bitcoin', b'private', b'gsmg', b'half', b'better', b'yinyang', b'yin', b'yang', b'5k', b'ky']:
        if kw in low:
            return True
    return False

# Candidatos para Mitad 1 (First Hint / Last Command / GSMG / Rabbit)
cands_part1 = [
    "ourfirsthintisyourlastcommand",
    "our first hint is your last command",
    "fourfirsthintisyourlastcommand",
    "four first hint is your last command",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "the flower blossoms through what seems to be a concrete surface",
    "theseedisplanted",
    "gsmg.io/theseedisplanted",
    "HASHTHETEXT",
    "hashthetext",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
    "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "1GSMG1",
    "half",
    "Half",
    "followthewhiterabbit",
    "whiterabbit",
    "rabbit",
    "konijn",
    "causality",
    "jacquefresco",
    "giveitjustonesecond",
    "heisenbergsuncertaintyprinciple",
    "THEMATRIXHASYOU",
]

# Candidatos para Mitad 2 (anstoo / Lucy / Duck / The One)
cands_part2 = [
    "anstoo",
    "ans too",
    "answertoo",
    "answer too",
    "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa",
    "17ucy1",
    "betterhalf",
    "Better Half",
    "better half",
    "lucy",
    "Lucy",
    "theone",
    "ciaobellao",
    "ciaobella",
    "ciao bella o",
    "duck",
    "eend",
    "luckyduck",
    "duckrabbit",
    "rabbitduck",
    "jastrow",
    "salvation",
    "Salvation",
    "Zion",
    "zion",
]

hits = []
total_ops = 0

print("[*] FASE 1: Combinaciones Duales (Part1 x Part2) sobre salph_inner completo (80B CT)...")
separators = ["", " ", "\n", ":", "-", "_", "+"]

for p1 in cands_part1:
    for p2 in cands_part2:
        combo_list = []
        for sep in separators:
            combo_list.append(f"{p1}{sep}{p2}")
            combo_list.append(f"{p2}{sep}{p1}")
            # Hashes
            h1 = hashlib.sha256(p1.encode('utf-8')).hexdigest()
            h2 = hashlib.sha256(p2.encode('utf-8')).hexdigest()
            combo_list.append(f"{h1}{sep}{h2}")
            combo_list.append(f"{h1[:32]}{h2[:32]}")
        
        for combo in combo_list:
            cb = combo.encode('utf-8', errors='ignore')
            for md_name in ['sha256', 'md5']:
                total_ops += 1
                key, iv = evp_openssl(cb, salt_full, md=md_name)
                cipher = AES.new(key, AES.MODE_CBC, iv)
                pt = cipher.decrypt(ct_full)
                valid_pad, clean = check_pkcs7(pt)
                if valid_pad and is_meaningful(clean):
                    hits.append(('salph_full', md_name, combo, clean))
                    print(f"🎉 HIT EN salph_full! KDF={md_name} | Key={combo[:40]} | Text={clean[:60]}")

print(f"[*] FASE 2: Descifrado independiente de Línea 1 (32B CT, 2 bloques)...")
for p1 in cands_part1:
    p1_bytes = p1.encode('utf-8')
    p1_hash = hashlib.sha256(p1_bytes).hexdigest().encode('utf-8')
    for cand in [p1_bytes, p1_hash]:
        for md_name in ['sha256', 'md5']:
            total_ops += 1
            key, iv = evp_openssl(cand, salt1, md=md_name)
            cipher = AES.new(key, AES.MODE_CBC, iv)
            pt = cipher.decrypt(ct1)
            valid_pad, clean = check_pkcs7(pt)
            if valid_pad and is_meaningful(clean):
                hits.append(('Line1_pad', md_name, p1, clean))
                print(f"🎉 HIT EN Line1 (con pad)! KDF={md_name} | Key={p1} | Text={clean[:40]}")
            # También evaluar sin padding (los 32 bytes completos)
            if is_meaningful(pt):
                hits.append(('Line1_raw32', md_name, p1, pt))
                print(f"🎉 HIT EN Line1 (raw 32B)! KDF={md_name} | Key={p1} | Text={pt[:40]}")

print(f"[*] FASE 3: Descifrado independiente de Línea 2 (48B CT, 3 bloques)...")
# Para Línea 2: probamos con IV de KDF, IV=ct1[-16:] (CBC chaining), IV=zeros, IV=salt
for p2 in cands_part2:
    p2_bytes = p2.encode('utf-8')
    p2_hash = hashlib.sha256(p2_bytes).hexdigest().encode('utf-8')
    for cand in [p2_bytes, p2_hash]:
        for md_name in ['sha256', 'md5']:
            key, iv = evp_openssl(cand, salt1, md=md_name)
            for iv_label, iv_val in [
                ('kdf_iv', iv),
                ('chain_iv', ct1[-16:]),
                ('zero_iv', bytes(16)),
                ('salt_iv', salt1 + salt1)
            ]:
                total_ops += 1
                cipher = AES.new(key, AES.MODE_CBC, iv_val)
                pt = cipher.decrypt(ct2)
                valid_pad, clean = check_pkcs7(pt)
                if valid_pad and is_meaningful(clean):
                    hits.append((f'Line2_{iv_label}_pad', md_name, p2, clean))
                    print(f"🎉 HIT EN Line2 ({iv_label})! KDF={md_name} | Key={p2} | Text={clean[:40]}")
                if is_meaningful(pt):
                    hits.append((f'Line2_{iv_label}_raw48', md_name, p2, pt))
                    print(f"🎉 HIT EN Line2 raw ({iv_label})! KDF={md_name} | Key={p2} | Text={pt[:40]}")

print("\n" + "="*60)
print(f"RESUMEN EXPERIMENTO 158 (Dos Mitades de salph_inner):")
print(f"Total operaciones AES evaluadas: {total_ops}")
print(f"Total hits válidos encontrados: {len(hits)}")
if hits:
    for h in hits:
        print(f"DETALLE HIT: {h}")
else:
    print("0 hits legibles encontrados.")
