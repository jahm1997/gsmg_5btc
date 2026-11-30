"""
Paso 4.89: Identidad Gemela 2,805 == 2,805, Diferencia 3,000 ("MMM"),
Par de 14 Romanos sin 'M' (14+14=28B Ancho Génesis), Divisibilidad 2,567 = 17 * 151,
pi(151) = 36 y Acoplamiento 28B + 36B = 64 BYTES EXACTOS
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
M91_str = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE".lower()
payload_91 = "".join(chr(ord('a') + (ord(dbbi_str[i]) - ord(M91_str[i])) % 26) for i in range(91)).upper()

prefix_21 = payload_91[:21]
tail_64 = payload_91[27:]
body_44 = tail_64[:44]
suf_16 = tail_64[48:64]

faed_yang = "".join(chr(ord('a') + (ord(faed_str[i]) - ord('a') + ord(M91_str[i % 91]) - ord('a')) % 26) for i in range(len(faed_str)))
faed_93_176 = faed_str[93:176]
yang_93_176 = faed_yang[93:176]

romans_u = set("IVXLCDM")
romans_l = set("ivxlcdm")
cdi_set = set("cdi")

rom_val = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000,
           'i': 1, 'v': 5, 'x': 10, 'l': 50, 'c': 100, 'd': 500, 'm': 1000}

# Control 3: Identidad Gemela 2,805 == 2,805 y Diferencia 3,000 ("MMM")
# 17 romanos de dbbi crudo
dbbi_cdi_17 = "".join(c for c in dbbi_str if c in cdi_set)
assert len(dbbi_cdi_17) == 17
sum_rom_dbbi_17 = sum(rom_val[c] for c in dbbi_cdi_17)
assert sum_rom_dbbi_17 == 2805

# 17 romanos de Yin tail_64 Celda (2,1)
yin_c21 = "".join(t for r, t in zip(dbbi_str[27:], tail_64) if r not in cdi_set and t.upper() in romans_u)
assert len(yin_c21) == 17 and yin_c21 == "XCXDDVMXMDXDXCMDL"
sum_rom_yin_c21 = sum(rom_val[c] for c in yin_c21)
assert sum_rom_yin_c21 == 5805
assert sum_rom_yin_c21 - sum_rom_dbbi_17 == 3000

# Retirar las 3 'M' de yin_c21
yin_c21_no_m = yin_c21.replace("M", "")
assert len(yin_c21_no_m) == 14 and yin_c21_no_m == "XCXDDVXDXDXCDL"
sum_rom_yin_14 = sum(rom_val[c] for c in yin_c21_no_m)
assert sum_rom_yin_14 == 2805 and sum_rom_yin_14 == sum_rom_dbbi_17

print("  [CONTROL 3] Identidad Gemela 2,805 == 2,805 y diferencia 3,000 ('MMM') verificadas al 100%:")
print(f"    - dbbi_cdi_17 (17 chars): suma romana = {sum_rom_dbbi_17}")
print(f"    - tail_64 Celda (2,1) (17 chars): suma romana = {sum_rom_yin_c21}")
print(f"    - Diferencia exacta: {sum_rom_yin_c21} - {sum_rom_dbbi_17} = 3000 == 3 * 1000 ('MMM')!")
print(f"    - Vector sin 'M' ('XCXDDVXDXDXCDL'): len = {len(yin_c21_no_m)} (ancho Génesis 14), suma = {sum_rom_yin_14} == 2,805!")

# Control 4: Yang Celda (2,1) sin 'm' (14 chars) y Par Gemelo 14 + 14 = 28
yang_c21 = "".join(t for r, t in zip(faed_93_176, yang_93_176) if r not in cdi_set and t in romans_l)
assert len(yang_c21) == 15 and yang_c21 == "ddxlxicxlmividd"
sum_rom_yang_c21 = sum(rom_val[c] for c in yang_c21)
assert sum_rom_yang_c21 == 3238

yang_c21_no_m = yang_c21.replace("m", "")
assert len(yang_c21_no_m) == 14 and yang_c21_no_m == "ddxlxicxlividd"
sum_rom_yang_14 = sum(rom_val[c] for c in yang_c21_no_m)
assert sum_rom_yang_14 == 2238 and 2238 == 6 * 373

# Ambos miden exactamente 14 caracteres (ancho Génesis 14!)
assert len(yin_c21_no_m) == 14 and len(yang_c21_no_m) == 14
assert len(yin_c21_no_m) + len(yang_c21_no_m) == 28 and 28 == 2 * 14
sum_28 = sum_rom_yin_14 + sum_rom_yang_14
assert sum_28 == 2805 + 2238 == 5043

print("  [CONTROL 4] Par Gemelo de 14 Romanos sin 'M' (14 + 14 = 28B) verificado al 100%:")
print(f"    - Yang c21 sin 'm' ('ddxlxicxlividd'): len = {len(yang_c21_no_m)} (ancho Génesis 14), suma = {sum_rom_yang_14}")
print(f"    - Par Gemelo 14 + 14: total = {len(yin_c21_no_m) + len(yang_c21_no_m)} BYTES (2 * 14), suma combinada = {sum_28}")

# Control 5: Divisibilidad 2,567 = 17 * 151, pi(151) = 36 y Acoplamiento 28B + 36B = 64B
diff_yin_yang = sum_rom_yin_c21 - sum_rom_yang_c21
assert diff_yin_yang == 2567
assert diff_yin_yang == 17 * 151

def es_primo(n):
    if n < 2: return False
    for d in range(2, int(n**0.5)+1):
        if n % d == 0: return False
    return True

assert es_primo(151)
pi_151 = sum(1 for p in range(2, 152) if es_primo(p))
assert pi_151 == 36

# tail_64 Celda (2,2): 36 doblemente no-romanos
tail_64_c22 = "".join(t for r, t in zip(dbbi_str[27:], tail_64) if r not in cdi_set and t.upper() not in romans_u)
assert len(tail_64_c22) == 36 and len(tail_64_c22) == pi_151

# Acoplamiento exacto 28B + 36B = 64B
assert len(yin_c21_no_m) + len(yang_c21_no_m) + len(tail_64_c22) == 28 + 36 == 64

print("  [CONTROL 5] Divisibilidad 2,567 = 17 * 151, pi(151) = 36 y Acoplamiento 28B + 36B = 64B verificados al 100%:")
print(f"    - Diferencia Yin c21 - Yang c21: 5805 - 3238 = {diff_yin_yang} == 17 * 151 (17 = len(yin_c21) = sum('dbbi')!)")
print(f"    - pi(151) = {pi_151} == len(tail_64 Celda 2,2) (36 caracteres doblemente no-romanos)!")
print(f"    - Acoplamiento universal: 28B (Par Gemelo 14+14) + 36B (Celda 2,2) = 64 BYTES EXACTOS!")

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
# 2. CONSTRUCCIÓN DE CANDIDATOS QUIRÚRGICOS (Paso 4.89)
# =============================================================================
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE CANDIDATOS: PAR GEMELO 14+14, IDENTIDAD 2,805 Y BLOQUE 64B")
print("=" * 80)

candidatos_raw = set()

def agregar_cand(c):
    if isinstance(c, str):
        c_bytes = c.encode("utf-8")
    elif isinstance(c, bytes):
        c_bytes = c
    else:
        return
    if len(c_bytes) >= 4:
        candidatos_raw.add(c_bytes)

b_yin14 = yin_c21_no_m.encode("ascii")     # 14B: "XCXDDVXDXDXCDL"
b_yang14 = yang_c21_no_m.encode("ascii")   # 14B: "ddxlxicxlividd"
b_par28 = b_yin14 + b_yang14               # 28B
b_par28_rev = b_yang14 + b_yin14           # 28B
b_tail36 = tail_64_c22.encode("ascii")      # 36B: tail_64 Celda (2,2)
b_prefix14 = prefix_21[7:21].encode("ascii") # 14B no-romanos de prefix_21
core_32_yin = bytes([ord(c) for c in body_44 if c not in romans_u])

# FAMILIA 1: El Par Gemelo de 14 Romanos (14 + 14 = 28B) y extensiones a 32B
print("  [Fam 1] Evaluando Par Gemelo de 14 Romanos (14+14=28B) y extensiones a 32B...")
pad4_list = [
    b"MMMm", b"DESK", b"dlcm", b"MDCL", b"YALS", b"GOOD", b"HAND", b"ANDY",
    b"YOUW", b"CIVI", b"1650", b"3000", b"2805", b"2238", b"5805", b"2567"
]

for p4 in pad4_list:
    agregar_cand(b_par28 + p4)
    agregar_cand(p4 + b_par28)
    agregar_cand(b_par28_rev + p4)
    agregar_cand(p4 + b_par28_rev)
    # Reversos de 32B
    agregar_cand((b_par28 + p4)[::-1])
    agregar_cand((p4 + b_par28)[::-1])
    # XOR con core_32_yin
    agregar_cand(bytes(a ^ b for a, b in zip(b_par28 + p4, core_32_yin)))
    agregar_cand(bytes(((a - 65) + (b - 65)) % 26 + 65 for a, b in zip(b_par28 + p4, core_32_yin)))
    agregar_cand(bytes(((a - 65) - (b - 65)) % 26 + 65 for a, b in zip(b_par28 + p4, core_32_yin)))

# Cruces con prefix_21 (14B no-romanos)
for p4 in [b"MMMm", b"DESK", b"dlcm", b"MDCL"]:
    k32_pre1 = b_yin14 + b_prefix14 + p4
    k32_pre2 = b_yang14 + b_prefix14 + p4
    agregar_cand(k32_pre1)
    agregar_cand(k32_pre2)
    agregar_cand(bytes(a ^ b for a, b in zip(k32_pre1, core_32_yin)))
    agregar_cand(bytes(a ^ b for a, b in zip(k32_pre2, core_32_yin)))

# Emparejamiento 1-a-1 de 14 <-> 14 caracteres
agregar_cand(bytes(a ^ b for a, b in zip(b_yin14, b_yang14.upper())))
agregar_cand(bytes(((a - 65) + (b - 65)) % 26 + 65 for a, b in zip(b_yin14, b_yang14.upper())))
agregar_cand(bytes(((a - 65) - (b - 65)) % 26 + 65 for a, b in zip(b_yin14, b_yang14.upper())))
agregar_cand(bytes(a ^ b for a, b in zip(b_yin14, b_prefix14)))
agregar_cand(bytes(a ^ b for a, b in zip(b_yang14.upper(), b_prefix14)))

# FAMILIA 2: La Igualdad 2,805 == 2,805 y Constantes
print("  [Fam 2] Evaluando igualdad 2,805 == 2,805, 'MMM'=3000 y divisibilidad 2,567 = 17 * 151...")
b_dbbi17 = dbbi_cdi_17.encode("ascii")
b_yin17 = yin_c21.encode("ascii")
b_yang15 = yang_c21.encode("ascii")

agregar_cand(b_yin17)
agregar_cand(b_dbbi17)
agregar_cand(b_yin14 + b"MMM")
agregar_cand(b"MMM" + b_yin14)
agregar_cand(b_yang14 + b"m")
agregar_cand(b"m" + b_yang14)

# Cruces de 32 bytes (17 + 15)
agregar_cand(b_yin17 + b_yang15)
agregar_cand(b_yang15 + b_yin17)
agregar_cand(b_dbbi17 + b_yang15)
agregar_cand(b_yang15 + b_dbbi17)
agregar_cand(bytes(a ^ b for a, b in zip(b_yin17 + b_yang15, core_32_yin)))
agregar_cand(bytes(a ^ b for a, b in zip(b_yang15 + b_yin17, core_32_yin)))

# Modulaciones con constantes clave sobre core_32_yin y b_par28+p4
constantes_clave = [2805 % 256, 5805 % 256, 3000 % 256, 2238 % 256, 5043 % 256, 9043 % 256, 2567 % 256, 151, 17, 36, 14, 28]
for cv in constantes_clave:
    agregar_cand(bytes((b + cv) % 256 for b in core_32_yin))
    agregar_cand(bytes((b - cv) % 256 for b in core_32_yin))
    agregar_cand(bytes(b ^ cv for b in core_32_yin))
    k32_par = b_par28 + b"MMMm"
    agregar_cand(bytes((b + cv) % 256 for b in k32_par))
    agregar_cand(bytes((b - cv) % 256 for b in k32_par))
    agregar_cand(bytes(b ^ cv for b in k32_par))
    k32_par2 = b_par28 + b"DESK"
    agregar_cand(bytes((b + cv) % 256 for b in k32_par2))
    agregar_cand(bytes(b ^ cv for b in k32_par2))

# FAMILIA 3: Acoplamiento 28B + 36B = 64 BYTES EXACTOS (pi(151) = 36)
print("  [Fam 3] Evaluando acoplamiento 28B + 36B = 64 BYTES EXACTOS...")
b_bloque64_a = b_par28 + b_tail36
b_bloque64_b = b_tail36 + b_par28
b_bloque64_c = b_par28_rev + b_tail36
b_bloque64_d = b_tail36 + b_par28_rev

for blk in [b_bloque64_a, b_bloque64_b, b_bloque64_c, b_bloque64_d]:
    agregar_cand(blk)
    agregar_cand(blk[:32])
    agregar_cand(blk[32:])
    agregar_cand(blk[:32][::-1])
    agregar_cand(blk[32:][::-1])
    agregar_cand(bytes(a ^ b for a, b in zip(blk[:32], core_32_yin)))
    agregar_cand(bytes(a ^ b for a, b in zip(blk[32:], core_32_yin)))
    # Ventanas deslizantes de 32B
    for i in range(0, 33):
        w = blk[i:i+32]
        agregar_cand(w)
        agregar_cand(w[::-1])

# Cruces de 32B entre b_tail36 (36B) y los pares de 14B
for i in range(len(b_tail36) - 17):
    w18 = b_tail36[i:i+18]
    agregar_cand(b_yin14 + w18)
    agregar_cand(w18 + b_yin14)
    agregar_cand(b_yang14 + w18)
    agregar_cand(w18 + b_yang14)

# Variaciones con separadores y etiquetas
for sep in [b"", b":", b"_", b"-"]:
    agregar_cand(b"2805" + sep + b_par28)
    agregar_cand(b"5805" + sep + b_par28)
    agregar_cand(b"3000" + sep + b_par28)
    agregar_cand(b"MMM" + sep + b_par28)
    agregar_cand(b"151" + sep + b_tail36[:28])
    agregar_cand(b"2567" + sep + b_par28)

candidatos_base = list(candidatos_raw)
print(f"Total candidatos base únicos generados: {len(candidatos_base)}")
assert 600 <= len(candidatos_base) <= 1800, f"Candidatos fuera de rango: {len(candidatos_base)}"
print(f"Verificación de rango: {len(candidatos_base)} está estrictamente entre 600 y 1800 candidatos únicos.")

# =============================================================================
# 3. EVALUACIÓN CRIPTOGRÁFICA OPENSSL EVP Y SECP256K1
# =============================================================================
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA OPENSSL EVP Y SECP256K1")
print("=" * 80)

total_eval_openssl = 0
total_eval_secp = 0
hits_secp = []
hits_salphaseion = []
hits_p32 = []
hits_cosmic = []

def probar_candado(ct_raw, cand_bytes, label):
    global total_eval_openssl
    h_sha = hashlib.sha256(cand_bytes).hexdigest()
    passwords = [
        h_sha.encode("ascii"),
        h_sha.upper().encode("ascii"),
        hashlib.sha256(cand_bytes).digest(),
        cand_bytes
    ]
    for pw in passwords:
        total_eval_openssl += 1
        res = evaluar_candidato_aes(ct_raw, pw, md="sha256")
        if res and res["valid_pad"] and res["racha"] >= 16:
            return {"label": label, "pw": pw, "res": res}
    return None

def probar_secp(cand_bytes, label):
    global total_eval_secp
    if len(cand_bytes) == 32:
        total_eval_secp += 1
        h160_c, h160_u = check_secp256k1_privkey(cand_bytes)
        if h160_c in (HASH160_HALF, HASH160_LUCY) or h160_u in (HASH160_HALF, HASH160_LUCY):
            return {"label": label, "cand": cand_bytes.hex(), "hit": True}
    return None

step_progress = 250
for idx, cand in enumerate(candidatos_base, 1):
    s_hit = probar_secp(cand, f"cand_{idx}")
    if s_hit:
        hits_secp.append(s_hit)
    
    h_sal = probar_candado(ct_salphaseion, cand, f"sal_{idx}")
    if h_sal:
        hits_salphaseion.append(h_sal)
    
    h_p32 = probar_candado(ct_p32_trail, cand, f"p32_{idx}")
    if h_p32:
        hits_p32.append(h_p32)
        
    h_cos = probar_candado(ct_cosmic, cand, f"cos_{idx}")
    if h_cos:
        hits_cosmic.append(h_cos)
        
    if idx % step_progress == 0 or idx == len(candidatos_base):
        t_el = time.time() - t0
        ops_sec = total_eval_openssl / t_el if t_el > 0 else 0
        print(f"  Progreso: {idx}/{len(candidatos_base)} candidatos | Ops OpenSSL: {total_eval_openssl} | Ops/s: {ops_sec:.1f}")

t_total = time.time() - t0

print("\n" + "=" * 80)
print("RESUMEN FINAL DE EJECUCIÓN (PASO 4.89)")
print("=" * 80)
print(f"Total candidatos base evaluados: {len(candidatos_base)}")
print(f"Total evaluaciones OpenSSL EVP:  {total_eval_openssl}")
print(f"Total evaluaciones SECP256K1:   {total_eval_secp}")
print(f"SECP Hits directos:             {len(hits_secp)}")
print(f"Hits en ct_salphaseion.txt:     {len(hits_salphaseion)}")
print(f"Hits en ct_p32_trailing.txt:    {len(hits_p32)}")
print(f"Hits en ct_cosmic.txt:          {len(hits_cosmic)}")
print(f"Tiempo total:                   {t_total:.2f} s ({total_eval_openssl / t_total:.1f} ops/s)")

resultados = {
    "paso": "4.89",
    "descripcion": "Identidad Gemela 2,805 == 2,805, Diferencia 3,000 (MMM), Par 14+14=28B Ancho Génesis, Divisibilidad 2,567 = 17 * 151, pi(151)=36 y Bloque 28B+36B=64B",
    "total_candidatos_base": len(candidatos_base),
    "total_evaluaciones_openssl": total_eval_openssl,
    "total_evaluaciones_secp": total_eval_secp,
    "secp_hits_directos": len(hits_secp),
    "hits_salphaseion": len(hits_salphaseion),
    "hits_p32": len(hits_p32),
    "hits_cosmic": len(hits_cosmic),
    "detalle_secp_hits": hits_secp,
    "detalle_hits_salphaseion": hits_salphaseion,
    "detalle_hits_p32": hits_p32,
    "detalle_hits_cosmic": hits_cosmic,
    "tiempo_segundos": round(t_total, 2)
}

res_path = BASE_DIR / "paso_4_89_results.json"
with open(res_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2)

print(f"\nResultados persistidos exitosamente en {res_path}")
