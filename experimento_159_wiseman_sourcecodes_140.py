#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 159: El 'Wise Man', la Línea 1616 de Bitcoin y el Factor 140 ('hundred fourty of the investment')
Auditoría sobre salph_inner, p32_trailing y ct_cosmic.
"""

import base64
import hashlib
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
    for kw in [b'salted__', b'u2fsdgvk', b'bitcoin', b'private', b'gsmg', b'half', b'better', b'yinyang', b'yin', b'yang']:
        if kw in low:
            return True
    return False

# Frases y tokens de 'Wise Man' y 'Source Codes'
wiseman_cands = [
    # 1. Referencias al código fuente de Bitcoin y Genesis Block
    "The Times 03/Jan/2009 Chancellor on brink of second bailout for banks",
    "The Times 03/Jan/2009",
    "Chancellor on brink of second bailout for banks",
    "second bailout for banks",
    "bailout for banks",
    "486604799",
    "1616",
    "main.cpp",
    "main.cpp#l1616",
    "0x736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854",
    "736B6E616220726F662074756F6C69616220646E6F63657320666F206B6E697262206E6F20726F6C6C65636E61684320393030322F6E614A2F33302073656D695420656854",
    "satoshi", "Satoshi", "Satoshi Nakamoto", "satoshinakamoto",
    
    # 2. Jacque Fresco / Venus Project
    "jacquefresco", "Jacque Fresco", "The Venus Project", "thevenusproject",
    "The future is fluid", "the future is ours to direct",
    
    # 3. Norton / McAfee
    "edward norton", "edward lawry norton", "norton", "norton's theorem",
    "john mcafee", "mcafee", "John McAfee",
    
    # 4. 'Hundred Fourty' (con 'u' y sin 'u')
    "140",
    "hundred fourty", "hundredfourty", "Hundred Fourty", "HUNDRED FOURTY",
    "hundred forty", "hundredforty", "Hundred Forty",
    "hundred fourty of the investment", "hundredfourtyoftheinvestment",
    "worth hundred fourty of the investment", "worthhundredfourtyoftheinvestment",
    "worth hundred fourty", "worthhundredfourty",
    "140 of the investment", "140 investment", "140%", "140x",
    
    # 5. Frases exactas del discurso del Arquitecto
    "return to the source codes", "returntothesourcecodes", "Return to the source codes",
    "the source codes", "thesourcecodes", "source codes", "sourcecodes",
    "reinserting the prime basics", "reinsertingtheprimebasics", "Reinserting the prime basics",
    "prime basics", "primebasics",
    "temporary dissemination of the code", "temporarydisseminationofthecode",
    "over twenty three ciphers sixteen encryptions and or seven intertwined passwords",
    "twenty three ciphers", "sixteen encryptions", "seven intertwined passwords",
    "23 ciphers 16 encryptions 7 intertwined passwords",
    "23 ciphers 16 encryptions and or 7 intertwined passwords",
    "23 16 7", "23, 16, 7", "23,16,7",
    "cataclysmic system crash", "cataclysmicsystemcrash",
    "killing your willpower", "killingyourwillpower",
    "extinction of the entireness of yourself",
    "ciao bella o", "ciaobellao",
]

cands = set()
for wc in wiseman_cands:
    cands.add(wc)
    cands.add(hashlib.sha256(wc.encode('utf-8')).hexdigest())

# Combinaciones cruzadas con 140
for base in [
    "returntothesourcecodes", "return to the source codes",
    "reinsertingtheprimebasics", "reinserting the prime basics",
    "main.cpp", "1616", "satoshi", "jacquefresco", "mcafee", "norton",
    "ciaobellao"
]:
    for f140 in ["140", "hundredfourty", "hundred fourty"]:
        cands.add(f"{base}{f140}")
        cands.add(f"{base} {f140}")
        cands.add(f"{f140}{base}")
        cands.add(f"{f140} {base}")

print(f"Total passphrases generadas en Exp 159: {len(cands)}")

hits = []
kdfs = [('sha256', 32, 16), ('md5', 32, 16)]
total_ops = 0

for target_name, (salt, ct) in targets.items():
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
                print(f"🎉 HIT EN {target_name}! KDF={md_name} | PW={pw[:50]}... | Text={clean[:60]}")

print("\n" + "="*60)
print(f"RESUMEN EXPERIMENTO 159:")
print(f"Total operaciones AES evaluadas: {total_ops}")
print(f"Total hits válidos encontrados: {len(hits)}")
if hits:
    for h in hits:
        print(f"DETALLE HIT: {h}")
else:
    print("0 hits legibles encontrados.")

