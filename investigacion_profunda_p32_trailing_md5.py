#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
INVESTIGACIÓN PROFUNDA DE ct_p32_trailing: EXPLORACIÓN FOCALIZADA EN MD5 / SHA256 / SHA1
Demostración de Ablación: Análisis de la vecindad léxica de suf_16 (onefsolive / funds to live),
                          M91, y evaluación contra el Oráculo Multicriterio SECP256K1.
"""

import sys
import os
import base64
import hashlib
import time
from pathlib import Path
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))

from gsmg_oracle import check_secp256k1_privkey

def openssl_kdf(password: bytes, salt: bytes, md: str = "sha256", key_len: int = 32, iv_len: int = 16):
    """Derivación OpenSSL EVP_BytesToKey estándar."""
    d = b""
    last = b""
    while len(d) < (key_len + iv_len):
        h = hashlib.new(md)
        h.update(last + password + salt)
        last = h.digest()
        d += last
    return d[:key_len], d[key_len:key_len + iv_len]

with open(BASE_DIR / "ct_p32_trailing.txt", "rb") as f:
    ct_p32 = base64.b64decode(b"".join(f.read().split()))

salt = ct_p32[8:16]
ciphertext = ct_p32[16:]

print("=" * 80)
print("INICIANDO INVESTIGACIÓN PROFUNDA DE ct_p32_trailing.txt (80B CT -> 64B Claves Privadas)")
print(f"Salt: {salt.hex()} | Longitud ciphertext: {len(ciphertext)} bytes (5 bloques AES)")
print("=" * 80)

# Construcción del espacio focalizado de candidatos
candidatos_set = set()

# 1. Componentes léxicos de la Receta y de suf_16
p1_list = ["yellowblueprimes", "479484"]
p2_list = ["matrixsumlist", "6108766549978798108108736759668"]
p3_list = ["ciaobellao", "lastwordsbeforearchichoice"]

suf_variants = [
    "onefsolive", "one f so live", "onefsou live", "one f so u live",
    "fundstolive", "funds to live", "needfundstolive", "need funds to live",
    "theyalsoneedfundstolive", "they also need funds to live",
    "yalsoneedfundstolive", "yalso need funds to live",
    "alsoneedfundstolive", "also need funds to live",
    "oneedfundstolive", "o need funds to live",
    "halfandbetterhalfandtheyalsoneedfundstolive",
    "half and better half and they also need funds to live",
    "theprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "the private keys belong to half and better half and they also need funds to live",
    "the private keys belong to half and better half",
    "theprivatekeysbelongtohalfandbetterhalf",
    "half and better half", "halfandbetterhalf",
    "UOBAJQTSGA", "uobajqtsga", "UOBXCAMVDJLQTSGA", "uobxcamvdjlqtsga",
    "XCMVDL", "xcmvdl", "DESK", "desk", "YALS", "yals"
]

# 1a. Cada variante de suf_16 sola (en mayúsculas, minúsculas, hashes)
for s in suf_variants:
    for txt in [s, s.lower(), s.upper(), s.capitalize()]:
        candidatos_set.add(txt.encode("utf-8"))
        h256 = hashlib.sha256(txt.encode("utf-8")).digest()
        candidatos_set.add(h256)
        candidatos_set.add(h256.hex().encode("ascii"))
        h_md5 = hashlib.md5(txt.encode("utf-8")).digest()
        candidatos_set.add(h_md5)
        candidatos_set.add(h_md5.hex().encode("ascii"))
        h_sha1 = hashlib.sha1(txt.encode("utf-8")).digest()
        candidatos_set.add(h_sha1)

# 1b. Recetas de 4 partes con suf_variants
for p1 in p1_list:
    for p2 in [p2_list[0]]:
        for p3 in [p3_list[0]]:
            for s in suf_variants:
                for sep in ["", " "]:
                    txt = f"{p1}{sep}{p2}{sep}{p3}{sep}{s}"
                    candidatos_set.add(txt.encode("utf-8"))
                    h256 = hashlib.sha256(txt.encode("utf-8")).digest()
                    candidatos_set.add(h256)
                    candidatos_set.add(h256.hex().encode("ascii"))
                    candidatos_set.add(hashlib.md5(txt.encode("utf-8")).digest())
                    candidatos_set.add(hashlib.sha1(txt.encode("utf-8")).digest())

# 1c. ciaobellao + suf_variant
for p3 in p3_list:
    for s in suf_variants:
        for sep in ["", " "]:
            txt = f"{p3}{sep}{s}"
            candidatos_set.add(txt.encode("utf-8"))
            candidatos_set.add(hashlib.sha256(txt.encode("utf-8")).digest())
            candidatos_set.add(hashlib.sha256(txt.encode("utf-8")).hexdigest().encode("ascii"))
            candidatos_set.add(hashlib.md5(txt.encode("utf-8")).digest())

# 2. Las frases literales del monólogo de Fase 3.2
monologue_phrases = [
    "in case you manage to crack this the private keys belong to half and better half and they also need funds to live",
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "the private keys belong to half and better half and they also need funds to live",
    "theprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "they also need funds to live", "theyalsoneedfundstolive",
    "raising the stakes without extra chances of winning",
    "a fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen",
    "fubcd-king & oracle-queen, thingky mvps",
    "FUBCDORA.LETHINGKYMVPS.JQZXW", "fubcdora.lethingkymvps.jqzxw",
    "FUBCDORA LETHINGKY MVPS JQZXW",
    "one for one, four for one", "one for one four for one", "1 4", "14"
]

for mp in monologue_phrases:
    candidatos_set.add(mp.encode("utf-8"))
    candidatos_set.add(mp.upper().encode("utf-8"))
    candidatos_set.add(mp.lower().encode("utf-8"))
    h256 = hashlib.sha256(mp.encode("utf-8")).digest()
    candidatos_set.add(h256)
    candidatos_set.add(h256.hex().encode("ascii"))
    candidatos_set.add(hashlib.md5(mp.encode("utf-8")).digest())
    candidatos_set.add(hashlib.sha1(mp.encode("utf-8")).digest())

# 3. La ristra de 149 dígitos
ristra_149 = "1516594312197240916917121375895181314154313141242815419131218121943312117161713714911091663"
candidatos_set.add(ristra_149.encode("ascii"))
candidatos_set.add(hashlib.sha256(ristra_149.encode("ascii")).digest())
candidatos_set.add(hashlib.sha256(ristra_149.encode("ascii")).hexdigest().encode("ascii"))

# 4. tail_64 y sus fragmentos
tail_64_str = "cpkwgbnadgjgdunnvmpabtafpaamjylzbuwerdnydeskuobcamvdjlqtsga"
candidatos_set.add(tail_64_str.encode("ascii"))
candidatos_set.add(tail_64_str.upper().encode("ascii"))
candidatos_set.add(hashlib.sha256(tail_64_str.encode("ascii")).digest())
candidatos_set.add(hashlib.sha256(tail_64_str.encode("ascii")).hexdigest().encode("ascii"))

print(f"Total candidatos focalizados generados: {len(candidatos_set)}")

hash_algos = ["md5", "sha256", "sha1", "ripemd160"]
total_ops = 0
matches_keys = []
matches_clean_pad16 = []
matches_ascii_high = []

t0 = time.time()

for cand in candidatos_set:
    for md in hash_algos:
        total_ops += 1
        key, iv = openssl_kdf(cand, salt, md=md, key_len=32, iv_len=16)
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        dec = cipher.decryptor()
        try:
            pt = dec.update(ciphertext) + dec.finalize()
        except Exception:
            continue
        if not pt:
            continue
        pad = pt[-1]
        if 1 <= pad <= 16 and pt[-pad:] == bytes([pad] * pad):
            unpadded = pt[:-pad]
            
            # Criterio A: pad == 16 exacto (64 bytes desempacados)
            if pad == 16 and len(unpadded) == 64:
                k1, k2 = unpadded[:32], unpadded[32:]
                m1, n1 = check_secp256k1_privkey(k1)
                m2, n2 = check_secp256k1_privkey(k2)
                matches_clean_pad16.append({
                    "cand": cand[:64].decode("latin-1", errors="replace"),
                    "md": md,
                    "k1_hex": k1.hex(),
                    "k2_hex": k2.hex(),
                    "m1": m1, "n1": n1,
                    "m2": m2, "n2": n2
                })
                if m1 or m2:
                    print(f"  [JACKPOT SECP256K1] {n1} / {n2} con clave: {cand[:40]}")
                    matches_keys.append((cand, md, k1.hex(), k2.hex()))

            # Criterio B: clave única de 32 bytes desempacada
            if len(unpadded) == 32:
                m, n = check_secp256k1_privkey(unpadded)
                if m:
                    print(f"  [JACKPOT SINGLE KEY] {n} con clave: {cand[:40]}")
                    matches_keys.append((cand, md, unpadded.hex(), None))

            # Criterio C: racha ASCII en unpadded
            racha = 0
            max_r = 0
            for b in unpadded:
                if 32 <= b <= 126 or b in (9, 10, 13):
                    racha += 1
                    if racha > max_r:
                        max_r = racha
                else:
                    racha = 0
            if max_r >= 20:
                matches_ascii_high.append({
                    "cand": cand[:64].decode("latin-1", errors="replace"),
                    "md": md,
                    "racha": max_r,
                    "preview": unpadded[:max_r].decode("latin-1", errors="replace")
                })
                print(f"  [HIT ASCII ALTO] racha={max_r} | md={md} | cand={cand[:30]} | text={unpadded[:max_r]}")

t_end = time.time()
dur = t_end - t0
print(f"\nEvaluación concluida en {dur:.3f} s ({total_ops / dur:.1f} ops/s):")
print(f"  - Total operaciones: {total_ops}")
print(f"  - Coincidencias con pad == 16 (64B exactos): {len(matches_clean_pad16)}")
print(f"  - Coincidencias con texto ASCII alto (racha >= 20): {len(matches_ascii_high)}")
print(f"  - Claves privadas SECP256K1 descubiertas: {len(matches_keys)}")

if matches_clean_pad16:
    print("\nDetalle de coincidencias con pad == 16:")
    for m in matches_clean_pad16[:5]:
        print(f"  cand={m['cand']} | md={m['md']} | k1={m['k1_hex'][:16]}... k2={m['k2_hex'][:16]}...")
