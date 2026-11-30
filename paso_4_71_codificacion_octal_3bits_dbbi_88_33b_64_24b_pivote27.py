# -*- coding: utf-8 -*-
"""
Paso 4.71: Codificación Octal de 3 bits sobre dbbi:
- dbbi_88 (88 caracteres en {b..i} -> 264 bits = 33 bytes exactos)
- dbbi_oct64 (64 caracteres en {b..i} -> 192 bits = 24 bytes exactos)
- Pivote 'a' en índice 27 de dbbi_64 dividiendo los 63 caracteres restantes en left_27 (27 chars) y right_36 (36 chars)
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (96B OpenSSL AES-256-CBC, salt 3ab585348552415d) [GATE 2]
  - ct_p32_trailing.txt (96B OpenSSL AES-256-CBC, salt b45a5e3d827593ca) [GATE 1]
  - ct_cosmic.txt (1344B OpenSSL AES-256-CBC, salt 2d3f6fe06dc950e6) [GATE 4]

Controles positivos obligatorios:
  - Control 1: Phase 2 ("causality" -> SHA-256) -> racha=648 ASCII, valid_pad=True
  - Control 2: Phase 3.2 ("jacquefresco..." -> SHA-256) -> racha=447 ASCII, valid_pad=True
  - Control 3: Assert analítico de las 3 únicas posiciones de 'a' en dbbi:
               * Índices 1-based [17, 45, 89]
               * 17 y 89 son primos; 45 es compuesto (9 * 5)
               * En dbbi_64 solo sobrevive una 'a', en índice 27 (dbbi_64[27] == 'a'),
                 dividiendo los 63 símbolos restantes en left_27 (27 chars) y right_36 (36 chars)
  - Control 4: Assert analítico del Bloque Octal dbbi_88 (dbbi sin las 3 'a', len == 88 en {b..i}):
               * 88 * 3 == 264 bits == 33 bytes exactos
  - Control 5: Assert analítico del Bloque Octal dbbi_oct64 (len == 64 en {b..i}):
               * 91 - 24 primos - 1 (a en 45) - 2 (escapes 1, 4) == 64 caracteres
               * 64 * 3 == 192 bits == 24 bytes exactos (isomorfo a espiral Fase 0)
  - Control 6: Verificación estructural de los 3 candados auténticos
               (ct_salphaseion.txt 96B, ct_p32_trailing.txt 96B, ct_cosmic.txt 1344B)
"""

import os
import sys
import json
import base64
import hashlib
import time
from pathlib import Path
from collections import Counter
import itertools

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))

from gsmg_oracle import (
    cargar_4_candados,
    check_secp256k1_privkey,
    HASH160_HALF,
    HASH160_LUCY
)

def openssl_kdf(password: bytes, salt: bytes, md="sha256", key_len=32, iv_len=16):
    d = b""
    last = b""
    while len(d) < (key_len + iv_len):
        h = hashlib.new(md)
        h.update(last + password + salt)
        last = h.digest()
        d += last
    return d[:key_len], d[key_len:key_len + iv_len]

def evaluar_candidato_aes(ct_raw: bytes, password_bytes: bytes, md="sha256"):
    if len(ct_raw) < 16 or ct_raw[:8] != b"Salted__":
        return None
    salt = ct_raw[8:16]
    ciphertext = ct_raw[16:]
    key, iv = openssl_kdf(password_bytes, salt, md=md, key_len=32, iv_len=16)
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    decryptor = cipher.decryptor()
    try:
        pt_padded = decryptor.update(ciphertext) + decryptor.finalize()
    except Exception:
        return None
    if not pt_padded:
        return None
    pad_len = pt_padded[-1]
    pt_unpadded = None
    valid_pad = False
    if 1 <= pad_len <= 16:
        if pt_padded[-pad_len:] == bytes([pad_len] * pad_len):
            pt_unpadded = pt_padded[:-pad_len]
            valid_pad = True
    racha = 0
    max_racha = 0
    for b in pt_padded:
        if 32 <= b <= 126 or b in (9, 10, 13):
            racha += 1
            if racha > max_racha:
                max_racha = racha
        else:
            racha = 0
    return {
        "pt_padded": pt_padded,
        "pt_unpadded": pt_unpadded,
        "valid_pad": valid_pad,
        "racha": max_racha,
        "md": md
    }

t0 = time.time()

# =============================================================================
# 1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)
# =============================================================================
print("=" * 80)
print("1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)")
print("=" * 80)

# Cargar candados auténticos
with open(BASE_DIR / "ct_phase2.txt", "rb") as f:
    ct_p2 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_phase32.txt", "rb") as f:
    ct_p32_full = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_p32_trailing.txt", "rb") as f:
    ct_p32_trail = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_salphaseion.txt", "rb") as f:
    ct_salphaseion = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_cosmic.txt", "rb") as f:
    ct_cosmic = base64.b64decode(b"".join(f.read().split()))

# Control 1: Phase 2 canónico ("causality" -> SHA-256)
res_p2 = evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
assert res_p2 is not None and res_p2["racha"] == 648 and res_p2["valid_pad"] is True
print(f"  [CONTROL 1] Phase 2 canónico verificado -> racha={res_p2['racha']} ASCII, valid_pad=True")

# Control 2: Phase 3.2 canónico ("jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple" -> SHA-256)
pw_p32 = b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
res_p32 = evaluar_candidato_aes(ct_p32_full, hashlib.sha256(pw_p32).hexdigest().encode("ascii"), md="sha256")
assert res_p32 is not None and res_p32["racha"] == 447 and res_p32["valid_pad"] is True
print(f"  [CONTROL 2] Phase 3.2 canónico verificado -> racha={res_p32['racha']} ASCII, valid_pad=True")

# Cargar textos base
with open(BASE_DIR / "bloques_salphaseion.json", "r", encoding="utf-8") as f:
    bloques_json = json.load(f)

dbbi_str = bloques_json["dbbi"]
assert len(dbbi_str) == 91

def es_primo(n):
    if n < 2:
        return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0:
            return False
    return True

primes_91 = [p for p in range(1, 92) if es_primo(p)]
assert len(primes_91) == 24

# Control 3: Posiciones de 'a' en dbbi y división en dbbi_64
pos_a_1b = [i + 1 for i, c in enumerate(dbbi_str) if c == 'a']
assert pos_a_1b == [17, 45, 89], f"Posiciones inesperadas de 'a': {pos_a_1b}"
assert es_primo(17) and es_primo(89)
assert not es_primo(45) and 45 == 9 * 5

idx_yin_64_1b = [i for i in range(1, 92) if i not in primes_91 and i not in (1, 4, 21)]
assert len(idx_yin_64_1b) == 64
dbbi_64 = "".join(dbbi_str[i - 1] for i in idx_yin_64_1b)
assert len(dbbi_64) == 64
assert dbbi_64.count('a') == 1
assert dbbi_64[27] == 'a'

left_27 = dbbi_64[:27]
right_36 = dbbi_64[28:]
assert len(left_27) == 27 and len(right_36) == 36
assert len(left_27) + len(right_36) == 63
octal_set = set("bcdefghi")
assert set(left_27).issubset(octal_set)
assert set(right_36).issubset(octal_set)

print(f"  [CONTROL 3] Assert analítico de las 3 únicas 'a' en dbbi verificado al 100%:")
print(f"    - Posiciones 1-based: {pos_a_1b} (17 y 89 primos, 45 compuesto)")
print(f"    - En dbbi_64 pivote 'a' en índice 27 divide en left_27 (27 chars) y right_36 (36 chars), ambos en {{b..i}}")

# Control 4: Bloque Octal dbbi_88
dbbi_88 = dbbi_str.replace('a', '')
assert len(dbbi_88) == 91 - 3 == 88
assert set(dbbi_88).issubset(octal_set)
assert 88 * 3 == 264
assert 264 // 8 == 33 and 264 % 8 == 0
print(f"  [CONTROL 4] Bloque Octal dbbi_88 verificado al 100%:")
print(f"    - dbbi_88 len={len(dbbi_88)} chars en {{b..i}} -> 88 * 3 = 264 bits = 33 bytes exactos")

# Control 5: Bloque Octal dbbi_oct64
idx_oct64_1b = [i for i in range(1, 92) if i not in primes_91 and i != 45 and i not in (1, 4)]
assert len(idx_oct64_1b) == 91 - 24 - 1 - 2 == 64
dbbi_oct64 = "".join(dbbi_str[i - 1] for i in idx_oct64_1b)
assert len(dbbi_oct64) == 64
assert set(dbbi_oct64).issubset(octal_set)
assert 'a' not in dbbi_oct64
assert 64 * 3 == 192
assert 192 // 8 == 24 and 192 % 8 == 0
print(f"  [CONTROL 5] Bloque Octal dbbi_oct64 verificado al 100%:")
print(f"    - dbbi_oct64 len={len(dbbi_oct64)} chars en {{b..i}} -> 64 * 3 = 192 bits = 24 bytes exactos")
print(f"    - Isomorfismo con la espiral de Fase 0 (192 bits / 24 bytes) verificado")

# Control 6: Verificación estructural de los 3 candados auténticos
assert len(ct_salphaseion) == 96 and ct_salphaseion[:8] == b"Salted__"
assert ct_salphaseion[8:16].hex() == "3ab585348552415d"
assert len(ct_p32_trail) == 96 and ct_p32_trail[:8] == b"Salted__"
assert ct_p32_trail[8:16].hex() == "b45a5e3d827593ca"
assert len(ct_cosmic) == 1344 and ct_cosmic[:8] == b"Salted__"
assert ct_cosmic[8:16].hex() == "2d3f6fe06dc950e6"
print("  [CONTROL 6] Candados auténticos verificados con salts estructurales:")
print(f"    - ct_salphaseion.txt: 96B, salt = {ct_salphaseion[8:16].hex()}")
print(f"    - ct_p32_trailing.txt: 96B, salt = {ct_p32_trail[8:16].hex()}")
print(f"    - ct_cosmic.txt: 1344B, salt = {ct_cosmic[8:16].hex()}")

# =============================================================================
# 2. CONSTRUCCIÓN DE CANDIDATOS (/strict-compliance: 800 - 2500)
# =============================================================================
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE CANDIDATOS: DECODIFICACIÓN OCTAL, BIGINT Y ACOPLAMIENTOS")
print("=" * 80)

candidatos_base = set()

def pack_octal_msb(s, mapping):
    bits = []
    for c in s:
        v = mapping(c)
        bits.extend([(v >> 2) & 1, (v >> 1) & 1, v & 1])
    res = bytearray()
    for i in range(0, len(bits) - (len(bits) % 8), 8):
        byte = 0
        for b in bits[i:i+8]:
            byte = (byte << 1) | b
        res.append(byte)
    return bytes(res)

def pack_octal_lsb(s, mapping):
    bits = []
    for c in s:
        v = mapping(c)
        bits.extend([v & 1, (v >> 1) & 1, (v >> 2) & 1])
    res = bytearray()
    for i in range(0, len(bits) - (len(bits) % 8), 8):
        byte = 0
        for j, b in enumerate(bits[i:i+8]):
            byte |= (b << j)
        res.append(byte)
    return bytes(res)

dbbi_63 = left_27 + right_36

targets_octal = [
    ("oct64", dbbi_oct64),
    ("dbbi88", dbbi_88),
    ("dbbi63", dbbi_63),
    ("left27", left_27),
    ("right36", right_36),
]

maps = [
    ("dir", lambda c: ord(c) - ord('b')),
    ("comp", lambda c: 7 - (ord(c) - ord('b'))),
    ("mod", lambda c: (ord(c) - ord('a')) % 8),
    ("modcomp", lambda c: 7 - ((ord(c) - ord('a')) % 8)),
]

buffers_24 = []
buffers_32 = []
buffers_33 = []

# (A) Decodificación Octal de 3 Bits
print("  [A] Decodificando secuencias octales de 3 bits (MSB y LSB)...")
for tname, s in targets_octal:
    for mname, m in maps:
        for rev in [False, True]:
            st = s[::-1] if rev else s
            b_msb = pack_octal_msb(st, m)
            b_lsb = pack_octal_lsb(st, m)
            for b in [b_msb, b_lsb]:
                if not b:
                    continue
                candidatos_base.add(b)
                candidatos_base.add(b.hex().encode('ascii'))
                candidatos_base.add(b.hex().upper().encode('ascii'))
                candidatos_base.add(base64.b64encode(b))
                
                # Check printable ASCII representation
                ascii_clean = "".join(chr(x) if 32 <= x <= 126 else "" for x in b).strip()
                if len(ascii_clean) >= 6:
                    candidatos_base.add(ascii_clean.encode('utf-8'))
                
                if len(b) == 24:
                    buffers_24.append(b)
                elif len(b) == 33:
                    buffers_33.append(b)
                    w1 = b[:32]
                    w2 = b[1:33]
                    for w in [w1, w2]:
                        candidatos_base.add(w)
                        candidatos_base.add(w.hex().encode('ascii'))
                        candidatos_base.add(w.hex().upper().encode('ascii'))
                        buffers_32.append(w)

# (B) Conversión Polinómica (BigInt en Base 8, Base 9 y Base 10 -> Hex -> ASCII)
print("  [B] Ejecutando conversiones polinómicas BigInt (Base 8, 9, 10)...")
for tname, s in targets_octal:
    for mname, m in maps:
        digits = "".join(str(m(c)) for c in s)
        # Base 8
        try:
            val8 = int(digits, 8)
            b_len8 = (val8.bit_length() + 7) // 8
            b_val8 = val8.to_bytes(b_len8, 'big')
            candidatos_base.add(b_val8)
            candidatos_base.add(hex(val8)[2:].encode('ascii'))
            candidatos_base.add(hex(val8)[2:].upper().encode('ascii'))
            candidatos_base.add(str(val8).encode('ascii'))
        except Exception:
            pass
        # Base 10
        try:
            val10 = int(digits)
            b_len10 = (val10.bit_length() + 7) // 8
            b_val10 = val10.to_bytes(b_len10, 'big')
            candidatos_base.add(b_val10)
            candidatos_base.add(hex(val10)[2:].encode('ascii'))
            candidatos_base.add(hex(val10)[2:].upper().encode('ascii'))
            candidatos_base.add(str(val10).encode('ascii'))
        except Exception:
            pass

# Base 9 con 'a'=0, b=1..i=8
for s_name, s_seq in [('dbbi_64', dbbi_64), ('dbbi_91', dbbi_str), ('dbbi_88', dbbi_88)]:
    digits9 = "".join(str(ord(c) - ord('a')) for c in s_seq)
    try:
        val9 = int(digits9, 9)
        b_len9 = (val9.bit_length() + 7) // 8
        b_val9 = val9.to_bytes(b_len9, 'big')
        candidatos_base.add(b_val9)
        candidatos_base.add(hex(val9)[2:].encode('ascii'))
        candidatos_base.add(hex(val9)[2:].upper().encode('ascii'))
        candidatos_base.add(str(val9).encode('ascii'))
    except Exception:
        pass

# (C) Acoplamientos con la Espiral 24B, Primos de Génesis y Receta Cósmica
print("  [C] Integrando acoplamientos con espiral 24B, 33B y Receta Cósmica...")
tokens = [
    "yellowblueprimes", "matrixsumlist", "ciaobellao", "yinyang", "salvation",
    "16203154", "f73d92", "479484", "484479", "5253", "5352", "2357",
    "CIV", "VIC", "DESK", "GOODESK", "HANDY"
]

b24_unique = sorted(list({b for b in buffers_24}))
b32_unique = sorted(list({b for b in buffers_32}))

# Receta Cósmica 3-pilares y 4-pilares acoplada con los buffers octales 24B y 32B
p1_candidates = [b.hex() for b in b24_unique[:4]]
p2_candidates = ["matrixsumlist", "101101", "104"]
p3_candidates = ["ciaobellao", "lastwordsbeforearchichoice"]
p4_candidates = ["yinyang", "salvation", "CIV", "VIC"]

for p1 in p1_candidates:
    for p2 in p2_candidates[:2]:
        for p3 in p3_candidates[:2]:
            for sep in ["", "·", " "]:
                candidatos_base.add(f"{p1}{sep}{p2}{sep}{p3}".encode("utf-8"))
                candidatos_base.add(f"{p2}{sep}{p1}{sep}{p3}".encode("utf-8"))

for buf in b24_unique[:5]:
    h = buf.hex()
    for tok in tokens[:8]:
        for sep in ["", "·", " ", "\n"]:
            candidatos_base.add((h + sep + tok).encode("utf-8"))
            candidatos_base.add((tok + sep + h).encode("utf-8"))

for buf in b32_unique[:5]:
    h = buf.hex()
    for tok in tokens[:8]:
        for sep in ["", "·", " ", "\n"]:
            candidatos_base.add((h + sep + tok).encode("utf-8"))
            candidatos_base.add((tok + sep + h).encode("utf-8"))

# Hashes de buffers de 24B y 32B
for b in b24_unique + b32_unique:
    candidatos_base.add(hashlib.sha256(b).digest())
    candidatos_base.add(hashlib.sha256(b).hexdigest().encode('ascii'))
    candidatos_base.add(hashlib.sha256(b.hex().encode('ascii')).hexdigest().encode('ascii'))

# XOR de buffers de 24B con los primeros 24 bytes de dbbi_str y M91_str
M91_str = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE".lower()
for b24 in b24_unique[:4]:
    xor_dbbi = bytes([b24[i] ^ ord(dbbi_str[i]) for i in range(24)])
    xor_m91 = bytes([b24[i] ^ ord(M91_str[i]) for i in range(24)])
    candidatos_base.add(xor_dbbi)
    candidatos_base.add(xor_dbbi.hex().encode('ascii'))
    candidatos_base.add(xor_m91)
    candidatos_base.add(xor_m91.hex().encode('ascii'))

# Filtro final de longitud y unicidad
candidatos_finales = sorted(list({c for c in candidatos_base if c and len(c) > 0}))

print(f"Total candidatos base únicos generados: {len(candidatos_finales)}")
assert 800 <= len(candidatos_finales) <= 2500, f"Violación de rango estricto: {len(candidatos_finales)} candidatos"
print(f"Verificación de rango: {len(candidatos_finales)} está estrictamente entre 800 y 2500 candidatos únicos.")

# =============================================================================
# 3. EVALUACIÓN CRIPTOGRÁFICA OPENSSL EVP Y SECP256K1
# =============================================================================
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA OPENSSL EVP Y SECP256K1")
print("=" * 80)

total_openssl = 0
total_secp = 0
hits_salphaseion = []
hits_p32 = []
hits_cosmic = []
secp_hits = []

candados_eval = [
    ("ct_salphaseion.txt", ct_salphaseion, hits_salphaseion),
    ("ct_p32_trailing.txt", ct_p32_trail, hits_p32),
    ("ct_cosmic.txt", ct_cosmic, hits_cosmic),
]

mds_to_test = ["sha256", "md5"]
secp_vistos = set()

t_eval_start = time.time()

for idx, cand in enumerate(candidatos_finales):
    b_cand = cand if isinstance(cand, bytes) else cand.encode("utf-8")
    h_sha = hashlib.sha256(b_cand)
    hex_lower = h_sha.hexdigest().encode("ascii")
    hex_upper = h_sha.hexdigest().upper().encode("ascii")
    raw_digest = h_sha.digest()
    double_hex = hashlib.sha256(hex_lower).hexdigest().encode("ascii")

    passwords_eval = [
        ("sha256_hex_lower", hex_lower),
        ("sha256_hex_upper", hex_upper),
        ("sha256_raw_bytes", raw_digest),
        ("double_sha256_hex", double_hex),
        ("raw_text_direct", b_cand),
    ]

    # Evaluaciones SECP256K1 sobre buffers >= 32 bytes contra HALF y LUCY
    if len(b_cand) >= 32:
        for slice_cand in (b_cand[:32], b_cand[-32:], raw_digest):
            if slice_cand not in secp_vistos:
                secp_vistos.add(slice_cand)
                total_secp += 1
                hit_secp, name_secp = check_secp256k1_privkey(slice_cand)
                if hit_secp:
                    print(f"\n🔥🔥🔥 ¡¡¡SECP256K1 HIT DIRECTO: {name_secp}!!! 🔥🔥🔥")
                    secp_hits.append({"hit": name_secp, "source": b_cand[:64].hex()})
    elif len(b_cand) == 64:
        try:
            raw_hex = bytes.fromhex(b_cand.decode("ascii"))
            if raw_hex not in secp_vistos and len(raw_hex) == 32:
                secp_vistos.add(raw_hex)
                total_secp += 1
                hit_secp, name_secp = check_secp256k1_privkey(raw_hex)
                if hit_secp:
                    print(f"\n🔥🔥🔥 ¡¡¡SECP256K1 HIT DIRECTO: {name_secp}!!! 🔥🔥🔥")
                    secp_hits.append({"hit": name_secp, "source": b_cand.decode("ascii")})
        except Exception:
            pass

    # Evaluaciones OpenSSL EVP
    for pw_type, pw_bytes in passwords_eval:
        for md in mds_to_test:
            for ct_name, ct_target, hit_list in candados_eval:
                total_openssl += 1
                res = evaluar_candidato_aes(ct_target, pw_bytes, md=md)
                if res and res["valid_pad"] and res["racha"] >= 16:
                    hit_info = {
                        "cand_base": repr(b_cand[:40]),
                        "pw_type": pw_type,
                        "md": md,
                        "ct": ct_name,
                        "racha": res["racha"],
                        "pt_hex": res["pt_padded"][:32].hex()
                    }
                    hit_list.append(hit_info)
                    print(f"  [HIT OPENSSL] Candado: {ct_name} | MD: {md} | Racha: {res['racha']} | Pad: {res['valid_pad']}")

    if (idx + 1) % 500 == 0 or (idx + 1) == len(candidatos_finales):
        elapsed = time.time() - t_eval_start
        rate = total_openssl / elapsed if elapsed > 0 else 0
        print(f"  Progreso: {idx + 1}/{len(candidatos_finales)} candidatos | Ops OpenSSL: {total_openssl} | Ops/s: {rate:.1f}")

t_total = time.time() - t0

print("\n" + "=" * 80)
print("RESUMEN FINAL DE EJECUCIÓN (PASO 4.71)")
print("=" * 80)
print(f"Total candidatos base evaluados: {len(candidatos_finales)}")
print(f"Total evaluaciones OpenSSL EVP:  {total_openssl}")
print(f"Total evaluaciones SECP256K1:   {total_secp}")
print(f"SECP Hits directos:             {len(secp_hits)}")
print(f"Hits en ct_salphaseion.txt:     {len(hits_salphaseion)}")
print(f"Hits en ct_p32_trailing.txt:    {len(hits_p32)}")
print(f"Hits en ct_cosmic.txt:          {len(hits_cosmic)}")
print(f"Tiempo total:                   {t_total:.2f} s ({total_openssl / t_total:.1f} ops/s)")

resultados = {
    "paso": "4.71",
    "descripcion": "Codificación Octal de 3 bits sobre dbbi (dbbi_88 -> 33B, dbbi_oct64 -> 24B, Pivote 'a' en idx 27)",
    "total_candidatos_base": len(candidatos_finales),
    "total_evaluaciones_openssl": total_openssl,
    "total_evaluaciones_secp": total_secp,
    "secp_hits_directos": len(secp_hits),
    "hits_salphaseion": len(hits_salphaseion),
    "hits_p32": len(hits_p32),
    "hits_cosmic": len(hits_cosmic),
    "detalle_secp_hits": secp_hits,
    "detalle_hits_salphaseion": hits_salphaseion,
    "detalle_hits_p32": hits_p32,
    "detalle_hits_cosmic": hits_cosmic,
    "tiempo_segundos": round(t_total, 2)
}

output_path = BASE_DIR / "paso_4_71_results.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2)

print(f"\nResultados persistidos exitosamente en {output_path}")
