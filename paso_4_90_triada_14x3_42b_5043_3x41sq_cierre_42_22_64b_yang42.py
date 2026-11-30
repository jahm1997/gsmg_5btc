"""
Paso 4.90: Tríada de Vectores de Ancho Génesis 14 (14+14+14 = 42B == yang_doble_norom_42 == faed_42b),
Factorización Cuadrática 5,043 = 3 * 41^2 (pi(41) = 13 == sum("agda")),
Cierres Exactos 42B + 22B = 64B (cfob_nz) y 56B + 8B = 64B (deskandy)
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

# Control 3: Factorización Cuadrática 5,043 = 3 * 41^2 y pi(41) = 13 == sum("agda")
assert 5043 == 3 * (41**2) and 41**2 == 1681

def es_primo(n):
    if n < 2: return False
    for d in range(2, int(n**0.5)+1):
        if n % d == 0: return False
    return True

assert es_primo(41)
pi_41 = sum(1 for p in range(2, 42) if es_primo(p))
assert pi_41 == 13 and 13 == (ord('a')-ord('a')+1) + (ord('g')-ord('a')+1) + (ord('d')-ord('a')+1) + (ord('a')-ord('a')+1)  # 1+7+4+1 = 13 == sum("agda")!

print("  [CONTROL 3] Factorización cuadrática 5,043 = 3 * 41^2 y pi(41) = 13 verificadas al 100%:")
print(f"    - Suma combinada Par Gemelo: 2,805 + 2,238 = 5,043 == 3 * 41^2 (3 vectores de ancho 14!)")
print(f"    - 41 es el 13.º número primo (pi(41) = 13 == sum('agda') == len(cfob_p0))!")

# Control 4: La Tríada de Vectores de Ancho Génesis 14 (14 + 14 + 14 = 42B)
# 1. prefix_norom_14: 14 chars de prefix_21 sin romans
prefix_norom_14 = "".join(c for c in prefix_21 if c not in romans_u)
assert len(prefix_norom_14) == 14 and prefix_norom_14 == "OZJBTQBRGEOZNB"
prefix_c12_c22 = "".join(t for r, t in zip(dbbi_str[:21], prefix_21) if r in cdi_set and t.upper() not in romans_u) + \
                 "".join(t for r, t in zip(dbbi_str[:21], prefix_21) if r not in cdi_set and t.upper() not in romans_u)
assert len(prefix_c12_c22) == 14 and prefix_c12_c22 == "QEOZJBTBRGOZNB"
assert Counter(prefix_norom_14) == Counter(prefix_c12_c22)

# 2. yin_rom_noM_14: 14 chars de tail_64 Celda (2,1) sin 'M'
yin_c21 = "".join(t for r, t in zip(dbbi_str[27:], tail_64) if r not in cdi_set and t.upper() in romans_u)
yin_rom_noM_14 = yin_c21.replace("M", "")
assert len(yin_rom_noM_14) == 14 and yin_rom_noM_14 == "XCXDDVXDXDXCDL"
assert sum(rom_val[c] for c in yin_rom_noM_14) == 2805

# 3. yang_rom_noM_14: 14 chars de yang 83 Celda (2,1) sin 'm'
yang_c21 = "".join(t for r, t in zip(faed_93_176, yang_93_176) if r not in cdi_set and t in romans_l)
yang_rom_noM_14 = yang_c21.replace("m", "")
assert len(yang_rom_noM_14) == 14 and yang_rom_noM_14 == "ddxlxicxlividd"
assert sum(rom_val[c] for c in yang_rom_noM_14) == 2238

triada_42 = (prefix_norom_14 + yin_rom_noM_14 + yang_rom_noM_14).encode("ascii")
assert len(triada_42) == 42

# yang_doble_norom_42 (Celda 2,2 de yang_int_74)
f_int = faed_str[97:171]
y_int = faed_yang[97:171]
yang_doble_norom_42 = "".join(t for r, t in zip(f_int, y_int) if r not in cdi_set and t not in romans_l).encode("ascii")
assert len(yang_doble_norom_42) == 42

# faed_42b empaquetado (42 bytes)
faed_42b = bytes(int(faed_str[i:i+2]) if faed_str[i:i+2].isdigit() else (ord(faed_str[i]) % 16 * 16 + ord(faed_str[i+1]) % 16) for i in range(0, 84, 2))
assert len(faed_42b) == 42

print("  [CONTROL 4] Tríada de Vectores de Ancho Génesis 14 (14 + 14 + 14 = 42B) verificada al 100%:")
print(f"    - Vector 1 (prefix_norom_14): len = {len(prefix_norom_14)} ({prefix_norom_14})")
print(f"    - Vector 2 (yin_rom_noM_14):  len = {len(yin_rom_noM_14)} ({yin_rom_noM_14}), suma = 2,805")
print(f"    - Vector 3 (yang_rom_noM_14): len = {len(yang_rom_noM_14)} ({yang_rom_noM_14}), suma = 2,238")
print(f"    - Tríada de 42B: len = {len(triada_42)} == len(yang_doble_norom_42) ({len(yang_doble_norom_42)}) == len(faed_42b) ({len(faed_42b)})!")

# Control 5: Cierres Exactos 42B + 22B = 64B y 56B + 8B = 64B
cfob_str = "cfobfdhgdobdgooiigdocdaoofidh"
cfob_nz = "".join(c for c in cfob_str if c != 'o').encode("ascii")
assert len(cfob_nz) == 22
assert len(triada_42) + len(cfob_nz) == 42 + 22 == 64

cfob_L14 = cfob_str[:14]
cfob_R14 = cfob_str[15:29]
assert len(cfob_L14) == 14 and len(cfob_R14) == 14 and cfob_str[14] == 'o'
cuarteto_56 = len(yin_rom_noM_14) + len(yang_rom_noM_14) + len(cfob_L14) + len(cfob_R14)
assert cuarteto_56 == 28 + 28 == 56 and 56 == abba1_str.count('b')

desk_andy_8 = (faed_str[93:97] + faed_str[172:176]).encode("ascii")  # "beaggaag"
assert len(desk_andy_8) == 8 and desk_andy_8 == b"beaggaag"
assert cuarteto_56 + len(desk_andy_8) == 56 + 8 == 64

print("  [CONTROL 5] Cierres exactos 42B + 22B = 64B y 56B + 8B = 64B verificados al 100%:")
print(f"    - 42B (Tríada) + 22B (cfob_nz: 11 cdi + 11 nocdi) = 64 BYTES EXACTOS!")
print(f"    - 56B (Cuarteto de 14B: 28B Par Gemelo + 28B mitades cfob) = 56 == count_b(abba1)!")
print(f"    - 56B + 8B (deskandy crudo 'beaggaag') = 64 BYTES EXACTOS!")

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
# 2. CONSTRUCCIÓN DE CANDIDATOS QUIRÚRGICOS (Paso 4.90)
# =============================================================================
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE CANDIDATOS: TRÍADA 42B, CIERRES A 64B Y MATRIZ 14x3")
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

b_v1 = prefix_norom_14.encode("ascii")
b_v1_alt = prefix_c12_c22.encode("ascii")
b_v2 = yin_rom_noM_14.encode("ascii")
b_v3 = yang_rom_noM_14.encode("ascii")
core_32_yin = bytes([ord(c) for c in body_44 if c not in romans_u])

# FAMILIA 1: Acoplamiento 42 == 42 == 42 y Permutaciones de la Tríada
print("  [Fam 1] Evaluando permutaciones de la Tríada de 42B y cruce con yang_doble_norom_42...")
v14_list = [b_v1, b_v2, b_v3]
perm_42_list = []
for p in itertools.permutations(v14_list):
    c42 = b"".join(p)
    perm_42_list.append(c42)
    agregar_cand(c42)
    agregar_cand(c42[::-1])
    # XOR con yang_doble_norom_42
    xor_42 = bytes(a ^ b for a, b in zip(c42, yang_doble_norom_42))
    agregar_cand(xor_42)
    # Ventanas de 32B
    for i in range(11):
        agregar_cand(c42[i:i+32])
        agregar_cand(xor_42[i:i+32])

# Intercalado por columnas de ancho 14 (3 filas x 14 columnas -> transposición)
col_interleaved_42 = bytes(v14_list[row][col] for col in range(14) for row in range(3))
agregar_cand(col_interleaved_42)
agregar_cand(col_interleaved_42[::-1])
for i in range(11):
    agregar_cand(col_interleaved_42[i:i+32])

# FAMILIA 2: Ensamblajes de 64 y 32 Bytes (42 + 22 = 64B y 56 + 8 = 64B)
print("  [Fam 2] Evaluando ensamblajes de 64B y 32B (42+22=64B y 56+8=64B)...")
# 42B + 22B = 64B
for c42 in perm_42_list + [yang_doble_norom_42, faed_42b]:
    blk64_1 = c42 + cfob_nz
    blk64_2 = cfob_nz + c42
    agregar_cand(blk64_1)
    agregar_cand(blk64_2)
    agregar_cand(blk64_1[:32])
    agregar_cand(blk64_1[32:])
    agregar_cand(blk64_2[:32])
    agregar_cand(blk64_2[32:])
    # Ventanas deslizantes de 32B
    for i in range(33):
        agregar_cand(blk64_1[i:i+32])
        agregar_cand(blk64_2[i:i+32])

# 42B + 21B + 1B = 64B
b_p21 = prefix_21.encode("ascii")
blk64_p21 = perm_42_list[0] + b_p21 + b"Y"
assert len(blk64_p21) == 64
agregar_cand(blk64_p21)
agregar_cand(blk64_p21[:32])
agregar_cand(blk64_p21[32:])

# 56B (Cuarteto de 14B) + 8B (deskandy) = 64B
b_cfob_L14 = cfob_L14.encode("ascii")
b_cfob_R14 = cfob_R14.encode("ascii")
blk56_a = b_v2 + b_v3 + b_cfob_L14 + b_cfob_R14
blk56_b = b_v1 + b_v2 + b_v3 + b_cfob_L14
assert len(blk56_a) == 56 and len(blk56_b) == 56

for blk56 in [blk56_a, blk56_b]:
    for d8 in [desk_andy_8, b"DESKANDY", b"beaggaag", b"deskandy"]:
        blk64 = blk56 + d8
        agregar_cand(blk64)
        agregar_cand(d8 + blk56)
        agregar_cand(blk64[:32])
        agregar_cand(blk64[32:])
        for i in range(33):
            agregar_cand(blk64[i:i+32])

# FAMILIA 3: Constantes de Cierre y Modulaciones
print("  [Fam 3] Evaluando modulaciones con constantes clave (5043, 1681, 41, 13, 2805, 2238)...")
const_list = [5043 % 256, 1681 % 256, 41, 13, 2805 % 256, 2238 % 256, 9043 % 256, 14, 28, 42, 56, 64]
for cv in const_list:
    agregar_cand(bytes((b + cv) % 256 for b in core_32_yin))
    agregar_cand(bytes((b - cv) % 256 for b in core_32_yin))
    agregar_cand(bytes(b ^ cv for b in core_32_yin))
    k32_t = perm_42_list[0][:32]
    agregar_cand(bytes((b + cv) % 256 for b in k32_t))
    agregar_cand(bytes(b ^ cv for b in k32_t))

# Variaciones con separadores
for sep in [b"", b":", b"_", b"-"]:
    agregar_cand(b"5043" + sep + core_32_yin)
    agregar_cand(b"41" + sep + core_32_yin)
    agregar_cand(b"1681" + sep + core_32_yin)
    agregar_cand(b"42" + sep + cfob_nz)
    agregar_cand(b"56" + sep + desk_andy_8)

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
print("RESUMEN FINAL DE EJECUCIÓN (PASO 4.90)")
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
    "paso": "4.90",
    "descripcion": "Tríada de Vectores de Ancho Génesis 14 (14+14+14=42B), 5043 = 3 * 41^2, Cierres 42B+22B=64B y 56B+8B=64B",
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

res_path = BASE_DIR / "paso_4_90_results.json"
with open(res_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2)

print(f"\nResultados persistidos exitosamente en {res_path}")
