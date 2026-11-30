# -*- coding: utf-8 -*-
"""
Paso 4.81: La Ecuación 74 = 17 (Romanos: 3888) + 57 (No-Romanos: 17 + 16 + 13 + 11)
y la Identidad 16 + 13 + 11 = 40 = len(abba2) en el Interior Yang yang_int_74:
1. En yang_int_74 (74 chars, faed_yang[97:171] entre GOODESK y HANDY):
   - Exactamente 17 numerales romanos: rom17_int = "dxlxicxlmdivlidcm" (suma = 3,888 = MMMDCCCLXXXVIII)
   - Exactamente 57 caracteres no-romanos: yang_int_norom_57
2. Partición según las 4 cabeceras [17, 16, 13, 11] (sum("dbbi")=17, sum("faed")=16, sum("agda")=13, sum("cfob")=11):
   - S_17 (len 17): misma longitud que los 17 numerales romanos rom17_int (17 <-> 17)
   - S_16 (len 16): misma longitud que suf_16 (16B)
   - S_13 (len 13): misma longitud que "matrixsumlist" (13B)
   - S_11 (len 11): misma longitud que diag11_dbbi (11B)
   - Suma de los 3 bloques S_16 + S_13 + S_11: 16 + 13 + 11 = 40 == len(abba2) == 40 bits de b"enter"
3. Identidades canónicas de 64 bytes:
   - 7 ("goodesk") + 57 (yang_int_norom_57) = 64 BYTES EXACTOS
   - 24 (dbbi_primes_24) + 40 (S_16 + S_13 + S_11) = 64 BYTES EXACTOS
4. Bloques derivados de 32 bytes:
   - 16 + 16 = 32 (S_16 + suf_16)
   - 19 + 13 = 32 (rom19 + S_13)
   - 21 + 11 = 32 (prefix_21 + S_11)
   - 17 + 15 = 32 (rom17_int + Blue primes 15)
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (96B OpenSSL AES-256-CBC, salt 3ab585348552415d) [GATE 2]
  - ct_p32_trailing.txt (96B OpenSSL AES-256-CBC, salt b45a5e3d827593ca) [GATE 1]
  - ct_cosmic.txt (1344B OpenSSL AES-256-CBC, salt 2d3f6fe06dc950e6) [GATE 4]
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
faed_str = bloques_json["faed"]
abba1_str = bloques_json["abba1"]
abba2_str = "abbaabababbabbbaabbbabaaabbaabababbbaaba"  # 40 bits = 'enter'
assert len(abba2_str) == 40

M91_str = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE".lower()
payload_91 = "".join(chr(ord('a') + (ord(dbbi_str[i]) - ord(M91_str[i])) % 26) for i in range(91)).upper()
prefix_21 = payload_91[:21]
tail_64 = payload_91[27:]
body_44 = tail_64[:44]
suf_16 = tail_64[48:64]
faed_yang = "".join(chr(ord('a') + (ord(faed_str[i]) - ord('a') + ord(M91_str[i % 91]) - ord('a')) % 26) for i in range(len(faed_str)))
romans_u = set("IVXLCDM")
romans_all = set("IVXLCDMivxlcdm")
val_rom = {'i': 1, 'v': 5, 'x': 10, 'l': 50, 'c': 100, 'd': 500, 'm': 1000}
core_32_yin = bytes([ord(c) for c in body_44 if c not in romans_u])
assert len(core_32_yin) == 32

# Control 3: Descomposición 74 = 17 + 57 = 17 + (17 + 40) en yang_int_74
yang_86 = faed_yang[90:176]
assert len(yang_86) == 86
goodesk = yang_86[:7]
handy = yang_86[-5:]
assert goodesk == "goodesk" and handy == "handy"

yang_int_74 = yang_86[7:-5]
assert len(yang_int_74) == 74

rom17_int = "".join(c for c in yang_int_74 if c in romans_all)
yang_int_norom_57 = "".join(c for c in yang_int_74 if c not in romans_all)

assert len(rom17_int) == 17
assert len(yang_int_norom_57) == 57
sum_rom_17 = sum(val_rom[c.lower()] for c in rom17_int)
assert sum_rom_17 == 3888  # MMMDCCCLXXXVIII

# Partición 17 + 16 + 13 + 11 = 57
assert 17 + 16 + 13 + 11 == 57
sum_40 = 16 + 13 + 11
assert sum_40 == 40 == len(abba2_str)

# Identidades de 64
assert len(goodesk) + len(yang_int_norom_57) == 7 + 57 == 64
def criba_primos(n):
    es_primo = [True] * (n + 1)
    es_primo[0] = es_primo[1] = False
    for p in range(2, int(n**0.5) + 1):
        if es_primo[p]:
            for i in range(p*p, n + 1, p):
                es_primo[i] = False
    return [p for p in range(2, n + 1) if es_primo[p]]

primos_91 = criba_primos(91)
assert len(primos_91) == 24
dbbi_primes_24 = "".join(dbbi_str[p - 1] for p in primos_91)
assert len(dbbi_primes_24) == 24
assert len(dbbi_primes_24) + sum_40 == 24 + 40 == 64

print(f"  [CONTROL 3] Descomposición 74 = 17 + 57 = 17 + (17 + 40) verificada al 100%:")
print(f"    - rom17_int: '{rom17_int}' (len 17, suma romana = {sum_rom_17} == MMMDCCCLXXXVIII)")
print(f"    - yang_int_norom_57: '{yang_int_norom_57}' (len 57 == 17 + 16 + 13 + 11)")
print(f"    - Bloque de 40: 16 + 13 + 11 = 40 == len(abba2) == 40 bits de 'enter'")
print(f"    - Identidades de 64B: 7 ('goodesk') + 57 = 64 | 24 (dbbi_primes) + 40 = 64")

# Control 4: Sub-bloques [S_17, S_16, S_13, S_11] y proyecciones
S_17 = yang_int_norom_57[:17]
S_16 = yang_int_norom_57[17:33]
S_13 = yang_int_norom_57[33:46]
S_11 = yang_int_norom_57[46:57]

assert len(S_17) == 17 == len(rom17_int)
assert len(S_16) == 16 == len(suf_16)
assert len(S_13) == 13 == len("matrixsumlist")
assert len(S_11) == 11

# Proyecciones sobre faed y M91
idx_norom57 = [97 + i for i, c in enumerate(yang_int_74) if c.upper() not in romans_u]
assert len(idx_norom57) == 57

faed_int_norom_57 = "".join(faed_str[i] for i in idx_norom57)
m91_int_norom_57 = "".join(M91_str[i % 91] for i in idx_norom57)

assert len(faed_int_norom_57) == 57
assert len(m91_int_norom_57) == 57

print(f"  [CONTROL 4] Sub-bloques [S_17, S_16, S_13, S_11] verificados al 100%:")
print(f"    - S_17: '{S_17}' (17)")
print(f"    - S_16: '{S_16}' (16)")
print(f"    - S_13: '{S_13}' (13)")
print(f"    - S_11: '{S_11}' (11)")
print(f"    - faed_int_norom_57: '{faed_int_norom_57}' (57)")
print(f"    - m91_int_norom_57:  '{m91_int_norom_57}' (57)")

# Control 5: Combinaciones de 32 Bytes y 64 Bytes derivadas de [17, 16, 13, 11]
rom19_yang = "".join(c for c in yang_86 if c in romans_all)
assert len(rom19_yang) == 19

# 15 Blue primes
blue_15 = "bbbbbgaehgbhhff"  # 15 celdas azules
assert len(blue_15) == 15

assert len(S_16) + len(suf_16) == 16 + 16 == 32
assert len(rom19_yang) + len(S_13) == 19 + 13 == 32
assert len(prefix_21) + len(S_11) == 21 + 11 == 32
assert len(rom17_int) + len(blue_15) == 17 + 15 == 32
assert len(goodesk) + len(yang_int_norom_57) == 7 + 57 == 64
assert len(dbbi_primes_24) + len(S_16 + S_13 + S_11) == 24 + 40 == 64

print(f"  [CONTROL 5] Bloques de 32 Bytes y 64 Bytes verificados al 100%:")
print(f"    - S_16 + suf_16: 16 + 16 = 32B")
print(f"    - rom19 + S_13:  19 + 13 = 32B")
print(f"    - pref21 + S_11: 21 + 11 = 32B")
print(f"    - rom17 + blue15: 17 + 15 = 32B")
print(f"    - goodesk + norom57: 7 + 57 = 64B")
print(f"    - dbbi_primes + S_40: 24 + 40 = 64B")

# Control 6: Verificación estructural de los 3 contenedores auténticos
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
# 2. CONSTRUCCIÓN DE CANDIDATOS (/strict-compliance: 600 - 1800)
# =============================================================================
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE CANDIDATOS: PARTICIÓN 74=17+57, CLAVES 32B Y ENSAMBLE 64B")
print("=" * 80)

mapping_dec = {chr(ord('a') + i): str(i + 1) for i in range(9)}
mapping_dec['o'] = '0'

def decode_bigint(s):
    try:
        digits = "".join(mapping_dec.get(c, '0') for c in s.lower())
        val = int(digits)
        h = hex(val)[2:]
        if len(h) % 2 != 0:
            h = "0" + h
        b = bytes.fromhex(h)
        return b, h
    except Exception:
        return None, None

candidates = set()

# (A) Acoplamiento 17 <-> 17 y 40 <-> 40
print("  [A] Evaluando acoplamientos 17 <-> 17 y 40 <-> 40...")

# 17 <-> 17
for s17_target in [S_17, faed_int_norom_57[:17], m91_int_norom_57[:17]]:
    candidates.add(s17_target.encode("ascii"))
    mod_17 = "".join(chr(ord('a') + (ord(a.lower()) - ord(b.lower())) % 26) for a, b in zip(s17_target, rom17_int))
    candidates.add(mod_17.encode("ascii"))
    xor_17 = bytes(ord(a) ^ ord(b) for a, b in zip(s17_target, rom17_int))
    candidates.add(xor_17)

# 40 <-> 40
S_40 = S_16 + S_13 + S_11
faed_S_40 = faed_int_norom_57[17:57]
m91_S_40 = m91_int_norom_57[17:57]

for s40 in [S_40, faed_S_40, m91_S_40]:
    candidates.add(s40.encode("ascii"))
    # Modulación con abba2_str (40 chars)
    xor_40 = bytes(ord(a) ^ (0 if b == 'a' else 1) for a, b in zip(s40, abba2_str))
    candidates.add(xor_40)

# (B) Bloques derivados de 32 Bytes
print("  [B] Construyendo y evaluando claves de 32 bytes (16+16, 19+13, 21+11, 17+15)...")

k32_16_16 = (S_16 + suf_16).encode("ascii")
k32_19_13 = (rom19_yang + S_13).encode("ascii")
k32_21_11 = (prefix_21 + S_11).encode("ascii")
k32_17_15 = (rom17_int + blue_15).encode("ascii")

k32_faed_16_16 = (faed_int_norom_57[17:33] + suf_16).encode("ascii")
k32_faed_19_13 = (rom19_yang + faed_int_norom_57[33:46]).encode("ascii")
k32_faed_21_11 = (prefix_21 + faed_int_norom_57[46:57]).encode("ascii")

pool_k32 = [
    k32_16_16, k32_19_13, k32_21_11, k32_17_15,
    k32_faed_16_16, k32_faed_19_13, k32_faed_21_11,
    core_32_yin
]

for k in pool_k32:
    candidates.add(k)
    candidates.add(k[::-1])
    candidates.add(k.hex().encode("ascii"))
    candidates.add(hashlib.sha256(k).digest())
    candidates.add(hashlib.sha256(k).hexdigest().encode("ascii"))

# Biparticiones 32B + 32B = 64B
for k1 in pool_k32[:5]:
    for k2 in pool_k32[:5]:
        if k1 != k2:
            candidates.add(k1 + k2)
            candidates.add(k2 + k1)
            xor_32 = bytes(a ^ b for a, b in zip(k1, k2))
            candidates.add(xor_32)
            for sep in [b"enter", b"\n", b"\r\n"]:
                candidates.add(k1 + sep + k2)

# (C) Bloques de 64 Bytes: 7 + 57 = 64 y 24 + 40 = 64
print("  [C] Ensamblando bloques de 64 bytes (7+57=64 y 24+40=64)...")

k64_A1 = (goodesk + yang_int_norom_57).encode("ascii")
k64_A2 = (goodesk + faed_int_norom_57).encode("ascii")
k64_B1 = (dbbi_primes_24 + S_40).encode("ascii")
k64_B2 = (dbbi_primes_24 + faed_S_40).encode("ascii")

pool_k64 = [k64_A1, k64_A2, k64_B1, k64_B2]

for k64 in pool_k64:
    candidates.add(k64)
    candidates.add(k64.lower())
    candidates.add(k64[:32])
    candidates.add(k64[32:])
    candidates.add(hashlib.sha256(k64).digest())
    candidates.add(hashlib.sha256(k64).hexdigest().encode("ascii"))
    b, h = decode_bigint(k64.decode("ascii"))
    if b:
        candidates.add(b)
        candidates.add(h.encode("ascii"))

# (D) Integración con Receta Cósmica y Pistas del Autor
print("  [D] Integrando con Receta Cósmica y directivas de autor...")

sub_blocks_bytes = [
    S_17.encode("ascii"), S_16.encode("ascii"), S_13.encode("ascii"), S_11.encode("ascii"),
    rom17_int.encode("ascii"), faed_int_norom_57[:17].encode("ascii"), m91_int_norom_57[:17].encode("ascii")
]

for p1 in [b"thispassword", b"lastwordsbeforearchichoice"]:
    for sep in ["·".encode("utf-8"), b" ", b"\n", b"enter"]:
        for p2 in [b"matrixsumlist", b"yellowblueprimes", b"dxlxicxlmdivlidcm"] + sub_blocks_bytes:
            candidates.add(p1 + sep + p2)
            candidates.add(p2 + sep + p1)
            for p3 in [b"CIV", b"104", b"57", b"40", b"17", b"3888", b"MMMDCCCLXXXVIII"]:
                candidates.add(p1 + sep + p2 + sep + p3)

# (E) Homólogos m91 de 32 bytes y complementos
k32_m91_16_16 = (m91_int_norom_57[17:33] + suf_16).encode("ascii")
k32_m91_19_13 = (rom19_yang + m91_int_norom_57[33:46]).encode("ascii")
k32_m91_21_11 = (prefix_21 + m91_int_norom_57[46:57]).encode("ascii")
k32_m91_17_15 = (m91_int_norom_57[:17] + blue_15).encode("ascii")

for k in [k32_m91_16_16, k32_m91_19_13, k32_m91_21_11, k32_m91_17_15]:
    candidates.add(k)
    candidates.add(k[::-1])
    candidates.add(hashlib.sha256(k).digest())
    candidates.add(hashlib.sha256(k).hexdigest().encode("ascii"))

# Filtrar y ordenar
candidatos_finales = sorted(list({c for c in candidates if c and len(c) > 0}))

# Ajustar rango si necesario [600, 1800]
if len(candidatos_finales) < 600:
    for base in [k32_16_16, k32_19_13, k32_21_11, k32_17_15, k64_A1[:32], k64_B1[:32]]:
        for suf in [b"3888", b"57", b"40", b"17", b"CIV", b"104", b"enter", b"\n"]:
            candidates.add(base + suf)
            candidates.add(suf + base)
    candidatos_finales = sorted(list({c for c in candidates if c and len(c) > 0}))

print(f"Total candidatos base únicos generados: {len(candidatos_finales)}")
assert 600 <= len(candidatos_finales) <= 1800, f"Violación de rango estricto: {len(candidatos_finales)} candidatos"
print(f"Verificación de rango: {len(candidatos_finales)} está estrictamente entre 600 y 1800 candidatos únicos.")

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
print("RESUMEN FINAL DE EJECUCIÓN (PASO 4.81)")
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
    "paso": "4.81",
    "descripcion": "Partición yang_int_74 (74=17+57=17+17+40), Suma 3888 y Bloques de 32B/64B",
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

output_path = BASE_DIR / "paso_4_81_results.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2)

print(f"\nResultados persistidos exitosamente en {output_path}")
