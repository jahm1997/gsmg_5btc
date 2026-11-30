# -*- coding: utf-8 -*-
"""
Paso 4.85: La Dualidad Posición-Subsecuencia 176 + 394 = 570 en faed / faed_yang,
el Teorema de Intercambio Biyectivo |A \\ B| == |B \\ A| == 133 y el Balance 331 == 331:
1. Partición Posicional y Criba CDI en faed (570 chars):
   - faed[:176] tiene longitud 176, y faed_cdi_176 tiene longitud 176 exacta
   - faed[176:570] tiene longitud 394, y faed_nocdi_394 tiene longitud 394 exacta
   - 176 + 394 = 570
2. Teorema de Intercambio Biyectivo:
   - A = {0..175} (primeras 176 posiciones de faed)
   - B = {k in [0..569] : faed[k] in {c, d, i}} (176 posiciones romanas de faed)
   - |A \\ B| == |B \\ A| == 133 == 7 * 19 (19B SubA / 19 romanos tail_64)
   - |A ∩ B| == 43 (isomorfo con los 43 caracteres no-romanos de agda)
3. Balance Bilateral 331 == 331 en faed[0:176]:
   - faed[0:90] (len 90): 68 no-romanos con suma 1..9 = 331
   - faed[90:176] (len 86): 65 no-romanos con suma 1..9 = 331
   - Suma total = 662 = 2 * 331 (331 es primo!)
   - faed[90:176]: 21 romanos con suma 1..9 = 100 == C en romano!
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

# Control 2: Phase 3.2 canónico ("jacquefresco..." -> SHA-256)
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
assert len(faed_str) == 570

M91_str = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE".lower()
payload_91 = "".join(chr(ord('a') + (ord(dbbi_str[i]) - ord(M91_str[i])) % 26) for i in range(91)).upper()
prefix_21 = payload_91[:21]
tail_64 = payload_91[27:]
body_44 = tail_64[:44]
suf_16 = tail_64[48:64]
faed_yang = "".join(chr(ord('a') + (ord(faed_str[i]) - ord('a') + ord(M91_str[i % 91]) - ord('a')) % 26) for i in range(len(faed_str)))
yang_86 = faed_yang[90:176]
yang_int_74 = faed_yang[97:171]
assert len(yang_86) == 86 and len(yang_int_74) == 74

romans_u = set("IVXLCDM")
core_32_yin = bytes([ord(c) for c in body_44 if c not in romans_u])
assert len(core_32_yin) == 32

def val_1_9(s):
    m = {chr(ord('a') + i): i + 1 for i in range(9)}
    return sum(m.get(c, 0) for c in s)

# Control 3: Dualidad Posición-Criba 176 + 394 = 570 y Teorema de Intercambio Biyectivo
faed_cdi_176 = "".join(c for c in faed_str if c in 'cdi')
faed_nocdi_394 = "".join(c for c in faed_str if c not in 'cdi')
assert len(faed_str[:176]) == 176 == len(faed_cdi_176)
assert len(faed_str[176:570]) == 394 == len(faed_nocdi_394)
assert 176 + 394 == 570

A = set(range(176))
B = set(k for k in range(570) if faed_str[k] in 'cdi')
diff_A_B = A - B
diff_B_A = B - A
inter_A_B = A & B

assert len(A) == 176 and len(B) == 176
assert len(diff_A_B) == 133 and len(diff_B_A) == 133
assert len(diff_A_B) == len(diff_B_A) == 133 == 7 * 19, "|A \\ B| == |B \\ A| == 133 == 7 * 19"
assert len(inter_A_B) == 43, "|A ∩ B| == 43 (isomorfo con los 43 no-romanos de agda)"

print("  [CONTROL 3] Dualidad Posición-Criba 176 + 394 = 570 y Teorema de Intercambio Biyectivo verificados al 100%:")
print(f"    - len(faed[0:176]) = 176 == len(faed_cdi_176) (176)")
print(f"    - len(faed[176:570]) = 394 == len(faed_nocdi_394) (394)")
print(f"    - Intercambio biyectivo: |A \\ B| = {len(diff_A_B)} == |B \\ A| = {len(diff_B_A)} (133 = 7 * 19!)")
print(f"    - Intersección |A ∩ B| = {len(inter_A_B)} (43 no-romanos de agda)")

# Control 4: Balance Bilateral 331 == 331 en faed[0:176]
faed_0_90 = faed_str[:90]
faed_90_176 = faed_str[90:176]
nocdi_0_90 = "".join(c for c in faed_0_90 if c not in 'cdi')
nocdi_90_176 = "".join(c for c in faed_90_176 if c not in 'cdi')
sum_nocdi_0_90 = val_1_9(nocdi_0_90)
sum_nocdi_90_176 = val_1_9(nocdi_90_176)

assert sum_nocdi_0_90 == 331 and sum_nocdi_90_176 == 331, "Balance 331 == 331 en faed[0:176]"
assert sum_nocdi_0_90 + sum_nocdi_90_176 == 662 == 2 * 331

cdi_90_176 = "".join(c for c in faed_90_176 if c in 'cdi')
assert len(cdi_90_176) == 21
assert val_1_9(cdi_90_176) == 100, "Suma de 21 CDI en faed[90:176] debe ser 100 == C en romano"

print("  [CONTROL 4] Balance Bilateral 331 == 331 verificado al 100%:")
print(f"    - sum_nocdi(faed[0:90]):  68 chars -> suma 1..9 = {sum_nocdi_0_90}")
print(f"    - sum_nocdi(faed[90:176]): 65 chars -> suma 1..9 = {sum_nocdi_90_176}")
print(f"    - Balance perfecto: {sum_nocdi_0_90} == {sum_nocdi_90_176} (331 es primo!) | Total = 662")
print(f"    - faed[90:176]: 21 CDI suman {val_1_9(cdi_90_176)} == 100 == C en romano!")

# Control 5: Assert analítico de Ventanas Interiores y Proyecciones
faed_93_176 = faed_str[93:176]  # 83 chars
faed_97_171 = faed_str[97:171]  # 74 chars
cdi_93_176 = "".join(c for c in faed_93_176 if c in 'cdi')
nocdi_93_176 = "".join(c for c in faed_93_176 if c not in 'cdi')
cdi_97_171 = "".join(c for c in faed_97_171 if c in 'cdi')
nocdi_97_171 = "".join(c for c in faed_97_171 if c not in 'cdi')

assert len(faed_93_176) == 83 and len(cdi_93_176) == 20 and len(nocdi_93_176) == 63
assert val_1_9(cdi_93_176) == 97 and val_1_9(nocdi_93_176) == 322
assert len(faed_97_171) == 74 and len(cdi_97_171) == 19 and len(nocdi_97_171) == 55
assert val_1_9(cdi_97_171) == 94 and val_1_9(nocdi_97_171) == 291

# Proyección yang_at_faed_cdi_176
idx_cdi_faed = sorted(list(B))
yang_at_faed_cdi_176 = "".join(faed_yang[k] for k in idx_cdi_faed)
assert len(yang_at_faed_cdi_176) == 176

print("  [CONTROL 5] Ventanas Interiores y Proyecciones verificadas al 100%:")
print(f"    - faed[93:176] (len 83): cdi=20 (suma 97), nocdi=63 (suma 322)")
print(f"    - faed[97:171] (len 74): cdi=19 (suma 94), nocdi=55 (suma 291)")
print(f"    - yang_at_faed_cdi_176: len={len(yang_at_faed_cdi_176)} (176 chars)")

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
# 2. CONSTRUCCIÓN DE CANDIDATOS: DUALIDAD 176/394, INTERCAMBIO Y ALINEACIONES
# =============================================================================
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE CANDIDATOS: DUALIDAD 176/394, INTERCAMBIO Y ALINEACIONES")
print("=" * 80)

candidates = set()

# FAMILIA 1: Alineación [90:176] (86 chars), [93:176] (83 chars), [97:171] (74 chars)
print("  [Fam 1] Evaluando alineación de faed_cdi_176 y yang_at_faed_cdi_176 contra yang_86...")

sub_cdi_86 = faed_cdi_176[90:176]
sub_cdi_83 = faed_cdi_176[93:176]
sub_cdi_74 = faed_cdi_176[97:171]

sub_yang_cdi_86 = yang_at_faed_cdi_176[90:176]
sub_yang_cdi_83 = yang_at_faed_cdi_176[93:176]
sub_yang_cdi_74 = yang_at_faed_cdi_176[97:171]

for s in [sub_cdi_86, sub_cdi_83, sub_cdi_74, sub_yang_cdi_86, sub_yang_cdi_83, sub_yang_cdi_74]:
    candidates.add(s.encode("ascii"))
    candidates.add(s.upper().encode("ascii"))
    candidates.add(s[:32].encode("ascii"))
    candidates.add(s[-32:].encode("ascii"))
    candidates.add(hashlib.sha256(s.encode("ascii")).digest())
    candidates.add(hashlib.sha256(s[:32].encode("ascii")).digest())
    candidates.add(hashlib.sha256(s[:32].encode("ascii")).hexdigest().encode("ascii"))

# Modulación entre sub_yang_cdi_86 y yang_86 (ambos de 86 chars)
mod_yang_86 = "".join(chr(ord('a') + (ord(a.lower()) - ord(b.lower())) % 26) for a, b in zip(sub_yang_cdi_86, yang_86))
xor_yang_86 = bytes(ord(a) ^ ord(b) for a, b in zip(sub_yang_cdi_86, yang_86))
candidates.add(mod_yang_86.encode("ascii"))
candidates.add(mod_yang_86[:32].encode("ascii"))
candidates.add(mod_yang_86[-32:].encode("ascii"))
candidates.add(xor_yang_86)
candidates.add(xor_yang_86[:32])

# Modulación de sub_yang_cdi_74 con yang_int_74 (ambos de 74 chars)
mod_yang_74 = "".join(chr(ord('a') + (ord(a.lower()) - ord(b.lower())) % 26) for a, b in zip(sub_yang_cdi_74, yang_int_74))
candidates.add(mod_yang_74.encode("ascii"))
candidates.add(mod_yang_74[:32].encode("ascii"))
candidates.add(mod_yang_74[-32:].encode("ascii"))

# FAMILIA 2: Intercambio Biyectivo |A \ B| <-> |B \ A| (133 posiciones)
print("  [Fam 2] Evaluando reemplazo biyectivo de 133 posiciones (|A \\ B| <-> |B \\ A|)...")

idx_A_diff = sorted(list(diff_A_B))
idx_B_diff = sorted(list(diff_B_A))
assert len(idx_A_diff) == len(idx_B_diff) == 133

# Reemplazo en faed[:176] de las posiciones no-romanas por las romanas del sufijo [176:570]
faed_swapped_list = list(faed_str[:176])
faed_swapped_rev_list = list(faed_str[:176])

for pos_a, pos_b in zip(idx_A_diff, idx_B_diff):
    faed_swapped_list[pos_a] = faed_str[pos_b]
for pos_a, pos_b in zip(idx_A_diff, reversed(idx_B_diff)):
    faed_swapped_rev_list[pos_a] = faed_str[pos_b]

faed_swapped_176 = "".join(faed_swapped_list)
faed_swapped_rev_176 = "".join(faed_swapped_rev_list)

for s176 in [faed_swapped_176, faed_swapped_rev_176]:
    candidates.add(s176.encode("ascii"))
    s86 = s176[90:176]
    s83 = s176[93:176]
    s74 = s176[97:171]
    for seg in [s86, s83, s74]:
        candidates.add(seg.encode("ascii"))
        candidates.add(seg[:32].encode("ascii"))
        candidates.add(seg[-32:].encode("ascii"))
        candidates.add(hashlib.sha256(seg[:32].encode("ascii")).digest())

# Reemplazo análogo en faed_yang[:176]
yang_swapped_list = list(faed_yang[:176])
for pos_a, pos_b in zip(idx_A_diff, idx_B_diff):
    yang_swapped_list[pos_a] = faed_yang[pos_b]
yang_swapped_176 = "".join(yang_swapped_list)

candidates.add(yang_swapped_176.encode("ascii"))
candidates.add(yang_swapped_176[90:176].encode("ascii"))
candidates.add(yang_swapped_176[90:176][:32].encode("ascii"))
candidates.add(yang_swapped_176[97:171].encode("ascii"))
candidates.add(yang_swapped_176[97:171][:32].encode("ascii"))

# FAMILIA 3: Acoplamiento con segmentos faed[422:513] (91 chars) y faed[513:570] (57 chars)
print("  [Fam 3] Integrando segmentos 91 y 57 de Partición B y constantes de autor...")

seg91_faed = faed_str[422:513]
seg91_yang = faed_yang[422:513]
seg57_faed = faed_str[513:570]
seg57_yang = faed_yang[513:570]

for s91 in [seg91_faed, seg91_yang]:
    candidates.add(s91.encode("ascii"))
    candidates.add(s91[:32].encode("ascii"))
    candidates.add(s91[-32:].encode("ascii"))
    mod_m91 = "".join(chr(ord('a') + (ord(a.lower()) - ord(b.lower())) % 26) for a, b in zip(s91, M91_str))
    candidates.add(mod_m91.encode("ascii"))
    candidates.add(mod_m91[:32].encode("ascii"))
    candidates.add(mod_m91[-32:].encode("ascii"))

for s57 in [seg57_faed, seg57_yang]:
    candidates.add(s57.encode("ascii"))
    candidates.add(s57[:32].encode("ascii"))

# Biparticiones 32B + 32B y Constantes Cósmicas
tokens_const = [
    b"133", b"43", b"331", b"100", b"176", b"394", b"233", b"570",
    b"3888", b"CIV", b"104", b"enter"
]

bases_cierre = [
    core_32_yin,
    tail_64[:32].encode("ascii"),
    tail_64[-32:].encode("ascii"),
    yang_86[:32].encode("ascii"),
    yang_86[-32:].encode("ascii"),
    sub_yang_cdi_86[:32].encode("ascii"),
    faed_swapped_176[90:122].encode("ascii"),
    yang_swapped_176[90:122].encode("ascii"),
]

for k1 in bases_cierre[:4]:
    for k2 in bases_cierre[:4]:
        if k1 != k2:
            candidates.add(k1 + k2)
            candidates.add(k2 + k1)
            xor_32 = bytes(a ^ b for a, b in zip(k1, k2))
            candidates.add(xor_32)
            for sep in [b"enter", b"\n", b"\r\n"]:
                candidates.add(k1 + sep + k2)

# Cruces con directivas de autor
for p1 in [b"thispassword", b"lastwordsbeforearchichoice"]:
    for sep in ["·".encode("utf-8"), b" ", b"\n", b"enter"]:
        for p2 in [b"matrixsumlist", b"yellowblueprimes", sub_cdi_86[:32].encode("ascii"), s74[:32].encode("ascii")]:
            candidates.add(p1 + sep + p2)
            candidates.add(p2 + sep + p1)
            for p3 in tokens_const[:6]:
                candidates.add(p1 + sep + p2 + sep + p3)

# Modulaciones complementarias
for base in bases_cierre[:6]:
    for tok in tokens_const[:8]:
        candidates.add(base + tok)
        candidates.add(tok + base)
        candidates.add(base + b"\n" + tok)

# Filtrar y ordenar
candidatos_finales = sorted(list({c for c in candidates if c and len(c) > 0}))

# Ajustar rango estricto [600, 1500]
if len(candidatos_finales) < 600:
    for base in bases_cierre:
        for tok in tokens_const:
            candidates.add(base + b" " + tok)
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
print("RESUMEN FINAL DE EJECUCIÓN (PASO 4.85)")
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
    "paso": "4.85",
    "descripcion": "Dualidad 176+394=570 en faed, Teorema de Intercambio Biyectivo (|A\\B|==|B\\A|==133), Balance 331==331 y Alineación yang_86",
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

output_path = BASE_DIR / "paso_4_85_results.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2)

print(f"\nResultados persistidos exitosamente en {output_path}")
