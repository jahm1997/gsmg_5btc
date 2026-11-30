#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 157: Hipótesis de 'Close Friends' - Números Amigos, Primos Gemelos y Co-referencias
"My close friends have the best chance of solving it (a few tried). But they don't have the skills some of you do. NOTE: that is a hint."
"reinserting the prime basics"
Evaluación sobre salph_inner, p32_trailing y ct_cosmic.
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

# Colección de candidatos
cands = set()

# 1. Números Amigos (Amicable Numbers / Friendly numbers)
amicable_pairs = [
    (220, 284),
    (1184, 1210),
    (2620, 2924),
    (5020, 5564),
    (6232, 6368),
    (10744, 10856),
    (12285, 14595),
    (17296, 18416),
    (63020, 76084),
    (66928, 66992),
    (67095, 71145),
    (69615, 87633),
    (79750, 88730),
]

for a, b in amicable_pairs:
    for sep in ["", " ", ",", ":", "-", "_", "+"]:
        cands.add(f"{a}{sep}{b}")
        cands.add(f"{b}{sep}{a}")
    cands.add(str(a + b))
    cands.add(str(abs(a - b)))
    cands.add(str(a * b))

# 2. Primos Gemelos (Twin Primes / Close Primes) hasta 200
twin_primes = [
    (3, 5), (5, 7), (11, 13), (17, 19), (29, 31), (41, 43),
    (59, 61), (71, 73), (101, 103), (107, 109), (137, 139),
    (149, 151), (179, 181), (191, 193), (197, 199)
]

for p1, p2 in twin_primes:
    for sep in ["", " ", ",", ":", "-", "_", "+"]:
        cands.add(f"{p1}{sep}{p2}")
        cands.add(f"{p2}{sep}{p1}")
    cands.add(str(p1 + p2))
    cands.add(str(p1 * p2))

# Lista completa de primos gemelos concatenada
cands.add("".join(f"{p1}{p2}" for p1, p2 in twin_primes))
cands.add("".join(f"{p1}" for p1, p2 in twin_primes))

# Los gemelos que intersectan los 11 primos de Ulam (7, 31, 71, 103, 151, 191)
ulam_twins = [(5, 7), (29, 31), (71, 73), (101, 103), (149, 151), (191, 193)]
cands.add("".join(f"{p1}{p2}" for p1, p2 in ulam_twins))
cands.add("".join(f"{p2}" for p1, p2 in ulam_twins)) # Los hermanos gemelos: 7, 31, 73, 101, 149, 193

# 3. Primos Primos (Cousin Primes, diff 4) y Primos Sexys (diff 6)
cousin_primes = [(3, 7), (7, 11), (13, 17), (19, 23), (37, 41), (43, 47), (67, 71), (79, 83), (97, 101), (103, 107), (109, 113), (127, 131), (163, 167), (193, 197)]
for p1, p2 in cousin_primes:
    cands.add(f"{p1}{p2}")
    cands.add(f"{p1} {p2}")

sexy_primes = [(5, 11), (7, 13), (11, 17), (13, 19), (17, 23), (23, 29), (31, 37), (37, 43), (41, 47), (47, 53), (53, 59), (61, 67), (67, 73), (73, 79), (83, 89), (97, 103), (101, 107), (103, 109), (107, 113), (131, 137), (151, 157), (157, 163), (167, 173), (173, 179), (191, 197)]
for p1, p2 in sexy_primes:
    cands.add(f"{p1}{p2}")
    cands.add(f"{p1} {p2}")

# 4. Expresiones lingüísticas de 'Close Friends' / 'Amigos'
friend_phrases = [
    "close friends", "closefriends", "CloseFriends", "CLOSE FRIENDS",
    "close friend", "closefriend", "CloseFriend",
    "my close friends", "myclosefriends", "MyCloseFriends",
    "friends", "Friends", "FRIENDS",
    "amicable", "amicable numbers", "amicablenumbers",
    "friendly numbers", "friendlynumbers",
    "twin primes", "twinprimes", "TwinPrimes",
    "prime basics", "primebasics", "reinserting the prime basics", "reinsertingtheprimebasics",
    # En neerlandés (lengua materna de Jrk Bgrt / GSMG)
    "vrienden", "goede vrienden", "goedevrienden", "beste vrienden", "bestevrienden",
    "hechte vrienden", "hechtevrienden", "mijn vrienden", "mijnvrienden",
    "amicale getallen", "amicalegetallen", "tweelingpriemen", "tweelingpriemgetallen",
    # Socios y personas clave
    "lucy", "Lucy", "LUCY", "hal", "Hal", "HAL",
    "hal and lucy", "halandlucy", "lucy and hal", "lucyandhal",
    "half and better half", "halfandbetterhalf",
    "jrk bgrt", "jrkbgrt", "Jrk Bgrt", "Jurek Bogert", "jurek", "Jurek", "sowut", "SoWut", "SOWUT",
]

for fp in friend_phrases:
    cands.add(fp)
    cands.add(hashlib.sha256(fp.encode('utf-8')).hexdigest())

# Añadir hashes sha256 de todos los candidatos numéricos
num_cands = [c for c in list(cands) if any(d.isdigit() for d in c)]
for nc in num_cands:
    cands.add(hashlib.sha256(nc.encode('utf-8')).hexdigest())

print(f"Total passphrases generadas en Exp 157: {len(cands)}")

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
                print(f"🎉 HIT EN {target_name}! KDF={md_name} | PW={pw} | Text={clean[:60]}")

print("\n" + "="*60)
print(f"RESUMEN EXPERIMENTO 157:")
print(f"Total operaciones AES evaluadas: {total_ops}")
print(f"Total hits válidos encontrados: {len(hits)}")
if hits:
    for h in hits:
        print(f"DETALLE HIT: {h}")
else:
    print("0 hits legibles encontrados.")

