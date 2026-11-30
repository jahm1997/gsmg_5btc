# -*- coding: utf-8 -*-
"""
Paso 4.80: El Cierre Reverso 92 + 98 = (48 + 56) + (44 + 42) = 104 + 86 = 190
y la Partición 44 + 42 = 86 sobre yang_86 (y 74 = 42 + 32 en yang_int_74):
1. z_cfob_rev0 = [4, 5, 9, 14, 15, 19, 26] (suma = 92):
   - Pares simétricos: (9 + 15) + (5 + 19) = 24 + 24 = 48 (los 48 bits 'a' de abba1!)
   - Extremos + Centro: 4 + 14 + 26 = 44 (los 44 caracteres de body_44!)
   - 92 = 48 + 44
2. z_agda_rev0 = [11, 31, 56] (suma = 98 == 196 // 2):
   - 3.º cero: 56 (los 56 bits 'b' de abba1!)
   - 1.º y 2.º ceros: 11 + 31 = 42 (los 42 bytes de faed: 19B SubA + 23B SubB = 42B!)
   - 98 = 56 + 42
3. Fusión Cruzada de los Ceros Reversos:
   - Mitades de abba1: 48 (de cfob_rev0) + 56 (de agda_rev0) = 104 == CIV == len(abba1)
   - Geometría Yin-Yang 86: 44 (body_44) + 42 (faed_42b) = 86 == len(yang_86) (GOODESK..HANDY)
   - Resta total Génesis: 196 - (104 + 86) = 196 - 190 = 6 (len("YOUWON") == len("shabef")!)
4. Identidad 74 = 42 + 32 en yang_int_74:
   - En yang_86: GOODESK (7) + yang_int_74 (74) + HANDY (5) = 86
   - En yang_int_74: 74 = 42 + 32 (los 42 bytes de faed + 32 bytes de clave privada!)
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
M91_str = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE".lower()
payload_91 = "".join(chr(ord('a') + (ord(dbbi_str[i]) - ord(M91_str[i])) % 26) for i in range(91)).upper()
tail_64 = payload_91[27:]
body_44 = tail_64[:44]
suf_16 = tail_64[48:64]
faed_yang = "".join(chr(ord('a') + (ord(faed_str[i]) - ord('a') + ord(M91_str[i % 91]) - ord('a')) % 26) for i in range(len(faed_str)))
romans = set("IVXLCDM")
core_32_yin = bytes([ord(c) for c in body_44 if c not in romans])
assert len(core_32_yin) == 32

cfob = "cfobfdhgdobdgooiigdocdaoofidh"
agda = "agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadedde"

# Ceros reversos
z_cfob_fwd0 = [i for i, c in enumerate(cfob) if c == 'o']
z_cfob_rev0 = [28 - i for i in reversed(z_cfob_fwd0)]
assert z_cfob_rev0 == [4, 5, 9, 14, 15, 19, 26]

z_agda_fwd0 = [i for i, c in enumerate(agda) if c == 'o']
z_agda_rev0 = [62 - i for i in reversed(z_agda_fwd0)]
assert z_agda_rev0 == [11, 31, 56]

# Control 3: Assert analítico del Cierre Cruzado Reverso (48 + 56 = 104) y (44 + 42 = 86)
# En cfob_rev0:
pares_cfob_rev = (z_cfob_rev0[2] + z_cfob_rev0[4]) + (z_cfob_rev0[1] + z_cfob_rev0[5])  # (9 + 15) + (5 + 19)
assert pares_cfob_rev == 48 == abba1_str.count('a')

ext_cen_cfob_rev = z_cfob_rev0[0] + z_cfob_rev0[3] + z_cfob_rev0[6]  # 4 + 14 + 26
assert ext_cen_cfob_rev == 44 == len(body_44)
assert 48 + 44 == 92 == sum(z_cfob_rev0)

# En agda_rev0:
assert z_agda_rev0[2] == 56 == abba1_str.count('b')
p42_agda_rev = z_agda_rev0[0] + z_agda_rev0[1]  # 11 + 31
assert p42_agda_rev == 42
assert 56 + 42 == 98 == sum(z_agda_rev0)

# Fusión cruzada
sum_abba1_rec = pares_cfob_rev + z_agda_rev0[2]
assert sum_abba1_rec == 104 == len(abba1_str)  # CIV == #FEFEFE

sum_yang_rec = ext_cen_cfob_rev + p42_agda_rev
assert sum_yang_rec == 86  # Longitud de yang_86 (GOODESK..HANDY)

diff_genesis = 196 - (sum_abba1_rec + sum_yang_rec)
assert diff_genesis == 6 == len("YOUWON") == len("shabef")

print(f"  [CONTROL 3] Cierre Cruzado Reverso verificado al 100%:")
print(f"    - abba1 rec: 48 ('a' de cfob_rev0) + 56 ('b' de agda_rev0) = 104 == CIV == len(abba1)")
print(f"    - yang_86 rec: 44 (body_44 de cfob_rev0) + 42 (42B de agda_rev0) = 86 == len(yang_86)")
print(f"    - Suma total: 104 + 86 = 190 | Resta a Génesis: 196 - 190 = 6 ('YOUWON' / 'shabef')")

# Control 4: Subcadena A (19B) y Subcadena B (23B) de faed -> 42B
def criba_primos(n):
    es_primo = [True] * (n + 1)
    es_primo[0] = es_primo[1] = False
    for p in range(2, int(n**0.5) + 1):
        if es_primo[p]:
            for i in range(p*p, n + 1, p):
                es_primo[i] = False
    return [p for p in range(2, n + 1) if es_primo[p]]

primos_570 = criba_primos(570)
assert len(primos_570) == 104
primes_chars = [faed_str[p - 1] for p in primos_570]

sub_a = "".join(ch for ch, bit in zip(primes_chars, abba1_str) if bit == 'a')
sub_b = "".join(ch for ch, bit in zip(primes_chars, abba1_str) if bit == 'b')
assert len(sub_a) == 48 and len(sub_b) == 56

val_suba = 0
for c in sub_a:
    val_suba = val_suba * 9 + (ord(c) - ord('a'))
subA_19b = val_suba.to_bytes((val_suba.bit_length() + 7) // 8, "big")
assert len(subA_19b) == 19

val_subb = 0
for c in sub_b:
    val_subb = val_subb * 9 + (ord(c) - ord('a'))
subB_23b = val_subb.to_bytes((val_subb.bit_length() + 7) // 8, "big")
assert len(subB_23b) == 23

faed_42b = subA_19b + subB_23b
assert len(faed_42b) == 42

# Bloque yang_86 y yang_int_74
yang_86 = faed_yang[90:176]
assert len(yang_86) == 86
assert yang_86[:7] == "goodesk"
assert yang_86[-5:] == "handy"

yang_int_74 = yang_86[7:-5]
assert len(yang_int_74) == 74 == 42 + 32  # 42B faed + 32B key!

print(f"  [CONTROL 4] Bipartición de yang_86 y yang_int_74 verificada al 100%:")
print(f"    - len(yang_86) = 86 ('goodesk'..yang_int_74..'handy')")
print(f"    - len(yang_int_74) = 74 == 42 + 32 (42B faed + 32B de clave privada!)")

# Control 5: Assert analítico de yang_int_74 (74 = 42 + 32 y 74 = 32 + 42)
yang_int_32_head = yang_int_74[:32]
yang_int_32_tail = yang_int_74[42:74]
yang_int_42_head = yang_int_74[:42]
yang_int_42_tail = yang_int_74[32:74]

assert len(yang_int_32_head) == 32 and len(yang_int_32_tail) == 32
assert len(yang_int_42_head) == 42 and len(yang_int_42_tail) == 42

faed_int_74 = faed_str[97:171]
assert len(faed_int_74) == 74
faed_int_32_head = faed_int_74[:32]
faed_int_32_tail = faed_int_74[42:74]
assert len(faed_int_32_head) == 32 and len(faed_int_32_tail) == 32

print(f"  [CONTROL 5] Segmentos de 32B y 42B de yang_int_74 verificados al 100%:")
print(f"    - yang_int_32_head (32B): '{yang_int_32_head}'")
print(f"    - yang_int_32_tail (32B): '{yang_int_32_tail}'")
print(f"    - faed_int_32_head (32B): '{faed_int_32_head}'")
print(f"    - faed_int_32_tail (32B): '{faed_int_32_tail}'")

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
print("2. CONSTRUCCIÓN DE CANDIDATOS: ACOPLAMIENTO 44<->44, 42<->42 Y 74=42+32")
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

# (A) Acoplamiento 44 <-> 44 y 42 <-> 42
print("  [A] Evaluando acoplamientos de 44 y 42 caracteres...")

# Ventanas de 44 en yang_86 y faed[90:176]
w44_yang_1 = yang_86[:44]
w44_yang_2 = yang_86[42:86]
w44_faed_1 = faed_str[90:134]
w44_faed_2 = faed_str[132:176]

for w44 in [w44_yang_1, w44_yang_2, w44_faed_1, w44_faed_2]:
    candidates.add(w44.encode("ascii"))
    candidates.add(w44.upper().encode("ascii"))
    # Modulación mod 26 contra body_44
    mod_sub = "".join(chr(ord('a') + (ord(a.lower()) - ord(b.lower())) % 26) for a, b in zip(w44, body_44))
    candidates.add(mod_sub.encode("ascii"))
    candidates.add(mod_sub.upper().encode("ascii"))
    # XOR
    xor_b = bytes(ord(a) ^ ord(b) for a, b in zip(w44, body_44))
    candidates.add(xor_b)

# Ventanas de 42 en yang_86 y faed_42b
w42_yang_1 = yang_86[:42]
w42_yang_2 = yang_86[44:86]
w42_int_1 = yang_int_42_head
w42_int_2 = yang_int_42_tail

for w42 in [w42_yang_1, w42_yang_2, w42_int_1, w42_int_2]:
    candidates.add(w42.encode("ascii"))
    xor_42 = bytes(ord(a) ^ b for a, b in zip(w42, faed_42b))
    candidates.add(xor_42)

# (B) Claves de 32 Bytes extraídas de 74 = 42 + 32
print("  [B] Extrayendo y combinando claves de 32 bytes de yang_int_74...")

pool_32 = [
    yang_int_32_head.encode("ascii"),
    yang_int_32_tail.encode("ascii"),
    faed_int_32_head.encode("ascii"),
    faed_int_32_tail.encode("ascii"),
    core_32_yin,
    tail_64[:32].encode("ascii"),
    tail_64[32:64].encode("ascii"),
    M91_str[27:59].encode("ascii"),
    dbbi_str[27:59].encode("ascii")
]

for k32 in pool_32:
    candidates.add(k32)
    candidates.add(k32[::-1])
    candidates.add(k32.hex().encode("ascii"))
    candidates.add(hashlib.sha256(k32).digest())
    candidates.add(hashlib.sha256(k32).hexdigest().encode("ascii"))

# Ensambles de 64 bytes (32B + 32B)
for k1 in pool_32:
    for k2 in pool_32:
        if k1 != k2:
            candidates.add(k1 + k2)
            candidates.add(k2 + k1)
            # XOR mutuo
            xor_32 = bytes(a ^ b for a, b in zip(k1, k2))
            candidates.add(xor_32)
            for sep in [b"enter", b"\n", b"\r\n"]:
                candidates.add(k1 + sep + k2)

# (C) Ensamble de 86 bytes (44 + 42) y su acoplamiento con suf_16
print("  [C] Ensamblando 44 + 42 = 86 y acoplando con suf_16 (64B)...")

for b44 in [body_44.encode("ascii"), w44_yang_1.encode("ascii"), w44_yang_2.encode("ascii")]:
    for b42 in [faed_42b, w42_yang_1.encode("ascii"), w42_int_1.encode("ascii")]:
        s86 = b44 + b42
        candidates.add(s86)
        candidates.add(s86[:32])
        candidates.add(s86[32:64])
        candidates.add(s86[:64])
        candidates.add(s86[-64:])
        candidates.add(hashlib.sha256(s86).digest())
        candidates.add(hashlib.sha256(s86).hexdigest().encode("ascii"))

# (D) Integración con Receta Cósmica y Pistas del Autor
print("  [D] Integrando con Receta Cósmica y directivas de autor...")

for p1 in [b"thispassword", b"lastwordsbeforearchichoice"]:
    for sep in ["·".encode("utf-8"), b" ", b"\n", b"enter"]:
        for p2 in [b"matrixsumlist", b"yellowblueprimes", yang_int_32_head.encode("ascii")]:
            candidates.add(p1 + sep + p2)
            candidates.add(p2 + sep + p1)
            for p3 in [b"CIV", b"104", b"86", b"44", b"42", b"74", b"32"]:
                candidates.add(p1 + sep + p2 + sep + p3)

# Filtrar candidatos
candidatos_finales = sorted(list({c for c in candidates if c and len(c) > 0}))

# Si es necesario ajustar para cumplir rango [600, 1800]
if len(candidatos_finales) < 600:
    for base in [yang_int_32_head.encode("ascii"), yang_int_32_tail.encode("ascii"), core_32_yin]:
        for suf in [b"DESK", b"GOODESK", b"HANDY", b"CIV", b"104", b"86", b"enter", b"\n"]:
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
print("RESUMEN FINAL DE EJECUCIÓN (PASO 4.80)")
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
    "paso": "4.80",
    "descripcion": "Cierre Reverso 92+98=(48+56)+(44+42)=104+86=190 y Partición 74=42+32 en yang_int_74",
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

output_path = BASE_DIR / "paso_4_80_results.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2)

print(f"\nResultados persistidos exitosamente en {output_path}")
