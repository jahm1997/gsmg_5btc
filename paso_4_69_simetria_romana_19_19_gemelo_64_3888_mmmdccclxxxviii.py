# -*- coding: utf-8 -*-
"""
Paso 4.69: Criptoanálisis de la Simetría Romana Gemela 19 <-> 19 (rom19_yin vs rom19_yang),
el Gemelo de 64 Bytes yang_norom_64 (83 - 19 = 64), la Constante Romana Máxima 3,888 (MMMDCCCLXXXVIII)
y la Biyección de 19 Bytes de Subcadena A de faed
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (96B OpenSSL AES-256-CBC, salt 3ab585348552415d) [GATE 2]
  - ct_p32_trailing.txt (96B OpenSSL AES-256-CBC, salt b45a5e3d827593ca) [GATE 1]
  - ct_cosmic.txt (1344B OpenSSL AES-256-CBC, salt 2d3f6fe06dc950e6) [GATE 4]

Controles positivos obligatorios:
  - Control 1: Phase 2 ("causality" -> SHA-256) -> racha=648 ASCII, valid_pad=True
  - Control 2: Phase 3.2 ("jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple" -> SHA-256) -> racha=447 ASCII, valid_pad=True
  - Control 3: Assert analítico del Isomorfismo Romano Gemelo 19 == 19:
               * rom19_yin == "XCXDDVMXMLDXDXCMVDL" (19 chars, suma romana == 5860)
               * rom19_yang == "DDXLXICXLMDIVLIDCMD" (19 chars, suma romana == 4888)
               * Interior Yang (74): 17 romanos "DXLXICXLMDIVLIDCM" cuya suma es 3888
                 (en romano estándar "MMMDCCCLXXXVIII", len 15 == 15 celdas Azules de Génesis)
               * Diferencias: 5860 - 4888 == 972 ("CMLXXII") y 7472 - 4888 == 2584 ("MMDLXXXIV" = F_18)
  - Control 4: Assert analítico del Gemelo Yang de 64 Bytes (83 - 19 == 64):
               * yang_norom_64, faed_norom_64 y m91_yang_norom_64 (64 chars exactos)
  - Control 5: Assert analítico de Subcadena A de faed (48 posiciones primas, Base-9 de 149 bits == 19B)
               biyectivo en dimensión con rom19_yin (19B) y rom19_yang (19B)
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

def int_to_roman(n):
    vals = [(1000, 'M'), (900, 'CM'), (500, 'D'), (400, 'CD'), (100, 'C'), (90, 'XC'), (50, 'L'), (40, 'XL'), (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')]
    res = ''
    for v, sym in vals:
        while n >= v:
            res += sym
            n -= v
    return res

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
faed_yang = "".join(chr(ord('a') + (ord(faed_str[i]) - ord('a') + ord(M91_str[i % 91]) - ord('a')) % 26) for i in range(len(faed_str)))

ROMAN_U = {'I', 'V', 'X', 'L', 'C', 'D', 'M'}
ROMAN_VALS = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}

# Control 3: Assert analítico del Isomorfismo Romano Gemelo 19 == 19
rom19_yin = "".join(c for c in tail_64 if c in ROMAN_U)
assert len(rom19_yin) == 19 and rom19_yin == "XCXDDVMXMLDXDXCMVDL"
sum_rom_yin = sum(ROMAN_VALS[c] for c in rom19_yin)
assert sum_rom_yin == 5860

yang_83 = faed_yang[93:176]
rom19_yang = "".join(c for c in yang_83 if c.upper() in ROMAN_U).upper()
assert len(rom19_yang) == 19 and rom19_yang == "DDXLXICXLMDIVLIDCMD"
sum_rom_yang = sum(ROMAN_VALS[c] for c in rom19_yang)
assert sum_rom_yang == 4888

yang_int_74 = faed_yang[97:171]
rom17_yang = "".join(c for c in yang_int_74 if c.upper() in ROMAN_U).upper()
assert len(rom17_yang) == 17 and rom17_yang == "DXLXICXLMDIVLIDCM"
sum_rom_int = sum(ROMAN_VALS[c] for c in rom17_yang)
assert sum_rom_int == 3888

rom_3888 = int_to_roman(3888)
assert rom_3888 == "MMMDCCCLXXXVIII"
assert len(rom_3888) == 15  # 15 celdas Azules de Génesis

diff_5860_4888 = sum_rom_yin - sum_rom_yang
assert diff_5860_4888 == 972
assert int_to_roman(972) == "CMLXXII"

diff_7472_4888 = 7472 - sum_rom_yang
assert diff_7472_4888 == 2584
assert int_to_roman(2584) == "MMDLXXXIV"

# Verificación de F_18 = 2584
fib = [0, 1]
for _ in range(17):
    fib.append(fib[-1] + fib[-2])
assert fib[18] == 2584

print(f"  [CONTROL 3] Isomorfismo Romano Gemelo 19 == 19 verificado al 100%:")
print(f"    - rom19_yin:  '{rom19_yin}' (19 chars, suma = {sum_rom_yin})")
print(f"    - rom19_yang: '{rom19_yang}' (19 chars, suma = {sum_rom_yang})")
print(f"    - Constante romana máxima: 3888 == '{rom_3888}' (15 letras == 15 Azules)")
print(f"    - Diferencias armónicas: 5860 - 4888 = 972 ('CMLXXII') | 7472 - 4888 = 2584 ('MMDLXXXIV' == F_18!)")

# Control 4: Assert analítico del Gemelo Yang de 64 Bytes (83 - 19 == 64)
idx_norom_83 = [93 + i for i, c in enumerate(yang_83) if c.upper() not in ROMAN_U]
assert len(idx_norom_83) == 64

yang_norom_64 = "".join(faed_yang[i] for i in idx_norom_83).upper()
faed_norom_64 = "".join(faed_str[i] for i in idx_norom_83).upper()
m91_yang_norom_64 = "".join(M91_str[i % 91] for i in idx_norom_83).upper()

assert len(yang_norom_64) == 64
assert len(faed_norom_64) == 64
assert len(m91_yang_norom_64) == 64

print(f"  [CONTROL 4] Gemelo Yang de 64 Bytes verificado al 100%:")
print(f"    - yang_norom_64:     '{yang_norom_64}' (64B)")
print(f"    - faed_norom_64:     '{faed_norom_64}' (64B)")
print(f"    - m91_yang_norom_64: '{m91_yang_norom_64}' (64B)")

# Control 5: Subcadena A de faed en Base 9 (149 bits == 19B)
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
assert len(sub_a) == 48

val_suba = 0
for c in sub_a:
    val_suba = val_suba * 9 + (ord(c) - ord('a'))

bit_len_suba = val_suba.bit_length()
byte_len_suba = (bit_len_suba + 7) // 8
subA_19b = val_suba.to_bytes(byte_len_suba, "big")

assert bit_len_suba == 149
assert byte_len_suba == 19
assert len(subA_19b) == 19
assert subA_19b.hex() == "10eb5a8d5890c25ab7eddc6908d5294145842c"
print(f"  [CONTROL 5] Subcadena A de faed (149 bits = 19B) verificada al 100%:")
print(f"    - 48 celdas 'a' en Base 9: 149 bits -> exactos 19 bytes (0x{subA_19b.hex()})")
print(f"    - Biyectivo en dimensión: rom19_yin (19B) == rom19_yang (19B) == subA_19b (19B)")

# Control 6: Verificación estructural de candados auténticos
assert len(ct_salphaseion) == 96 and ct_salphaseion[8:16].hex() == "3ab585348552415d"
assert len(ct_p32_trail) == 96 and ct_p32_trail[8:16].hex() == "b45a5e3d827593ca"
assert len(ct_cosmic) == 1344 and ct_cosmic[8:16].hex() == "2d3f6fe06dc950e6"

candados_eval = {
    "ct_salphaseion.txt": ct_salphaseion,
    "ct_p32_trailing.txt": ct_p32_trail,
    "ct_cosmic.txt": ct_cosmic
}
print(f"  [CONTROL 6] Candados auténticos verificados con salts estructurales:")
print(f"    - ct_salphaseion.txt: 96B, salt = {ct_salphaseion[8:16].hex()}")
print(f"    - ct_p32_trailing.txt: 96B, salt = {ct_p32_trail[8:16].hex()}")
print(f"    - ct_cosmic.txt: 1344B, salt = {ct_cosmic[8:16].hex()}")

# =============================================================================
# 2. CONSTRUCCIÓN DE CANDIDATOS QUIRÚRGICOS (800 <= N <= 2500)
# =============================================================================
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE CANDIDATOS: GEMELOS 64B, ACOPLAMIENTO 19B Y CONSTANTE 3888")
print("=" * 80)

candidatos_base = set()

def registrar(c):
    if c is None:
        return
    if isinstance(c, str):
        c = c.strip().encode("utf-8")
    if isinstance(c, (bytes, bytearray)):
        b = bytes(c)
        if len(b) > 0:
            candidatos_base.add(b)

# --- (A) Acoplamiento Byte a Byte de los Gemelos de 64 Caracteres ---
print("  [A] Construyendo acoplamientos de gemelos de 64 bytes...")

pairs_64 = [
    (tail_64, yang_norom_64),
    (tail_64, faed_norom_64),
    (yang_norom_64, m91_yang_norom_64),
]

for s1, s2 in pairs_64:
    add_m = "".join(chr((ord(s1[i]) - ord('A') + ord(s2[i]) - ord('A')) % 26 + ord('A')) for i in range(64))
    sub_m = "".join(chr((ord(s1[i]) - ord(s2[i])) % 26 + ord('A')) for i in range(64))
    registrar(add_m)
    registrar(add_m.lower())
    registrar(sub_m)
    registrar(sub_m.lower())
    xor_b = bytes(a ^ b for a, b in zip(s1.encode("ascii"), s2.encode("ascii")))
    registrar(xor_b)
    registrar(xor_b.hex())
    # Biparticiones en 32 bytes
    for half in (s1[:32], s1[32:], s2[:32], s2[32:], add_m[:32], add_m[32:], sub_m[:32], sub_m[32:]):
        registrar(half)
        registrar(half.lower())
        registrar(f"{half}\nenter")

# --- (B) Acoplamiento 19 <-> 19 <-> 19B ---
print("  [B] Construyendo acoplamientos 19B y diferencias de valores romanos...")

registrar(subA_19b)
registrar(subA_19b.hex())

rom_add19 = "".join(chr((ord(rom19_yin[i]) - ord('A') + ord(rom19_yang[i]) - ord('A')) % 26 + ord('A')) for i in range(19))
rom_sub19 = "".join(chr((ord(rom19_yin[i]) - ord(rom19_yang[i])) % 26 + ord('A')) for i in range(19))
registrar(rom_add19)
registrar(rom_sub19)

xor_19_a = bytes(a ^ b for a, b in zip(rom19_yin.encode("ascii"), subA_19b))
xor_19_b = bytes(a ^ b for a, b in zip(rom19_yang.encode("ascii"), subA_19b))
registrar(xor_19_a)
registrar(xor_19_b)

diff_vals = "".join(str(abs(ROMAN_VALS[rom19_yin[k]] - ROMAN_VALS[rom19_yang[k]])) for k in range(19))
sum_vals = "".join(str(ROMAN_VALS[rom19_yin[k]] + ROMAN_VALS[rom19_yang[k]]) for k in range(19))
registrar(diff_vals)
registrar(sum_vals)

# --- (C) Constante Romana Máxima 3888 y Receta Cósmica ---
print("  [C] Integrando constante romana 3888 y Receta Cósmica...")

tokens_C = [
    "3888", "MMMDCCCLXXXVIII", "mmmdccclxxxviii",
    "4888", "972", "CMLXXII", "cmlxxii",
    "2584", "MMDLXXXIV", "mmdlxxxiv",
    "1665", "MDCLXV", "mdclxv",
    "DESK", "GOODESK", "HANDY", "YOUWON", "YALS", "ALS", "ONEFSOLIVE"
]

for t in tokens_C:
    registrar(t)
    registrar(f"{t}\nenter")
    registrar(f"thispassword\n{t}")

p1_opts = ["yellowblueprimes", "MMMDCCCLXXXVIII", "3888", "4888", "2584", "479484", "16203154"]
p2_opts = ["matrixsumlist", "6108766549978798108108736759668", "CIV"]
p3_opts = ["ciaobellao", "lastwordsbeforearchichoice"]
p4_opts = ["yinyang", "MMMDCCCLXXXVIII", "GOODESK", "HANDY", "DESK", "104", "42"]

for p1 in p1_opts:
    for p2 in p2_opts:
        for p3 in p3_opts:
            # 4 Pilares
            for p4 in p4_opts:
                for sep in ["·", "", " "]:
                    registrar(f"{p1}{sep}{p2}{sep}{p3}{sep}{p4}".encode("utf-8"))
                    if sep == "·":
                        registrar(f"{p1}{sep}{p2}{sep}{p3}{sep}{p4}".encode("latin-1"))
            # 3 Pilares
            for sep in ["·", " · ", "", " ", "\n", "enter"]:
                registrar(f"{p1}{sep}{p2}{sep}{p3}".encode("utf-8"))
                if "·" in sep:
                    registrar(f"{p1}{sep}{p2}{sep}{p3}".encode("latin-1"))

print(f"Total candidatos base únicos generados: {len(candidatos_base)}")
assert 800 <= len(candidatos_base) <= 2500, f"Error: candidatos ({len(candidatos_base)}) fuera del rango [800, 2500]"
print(f"Verificación de rango: {len(candidatos_base)} está estrictamente entre 800 y 2500 candidatos únicos.")

# =============================================================================
# 3. EVALUACIÓN CRIPTOGRÁFICA UNIVERSAL BAJO LA LEY 'shabef' Y SECP256K1
# =============================================================================
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA OPENSSL EVP Y SECP256K1")
print("=" * 80)

total_evaluaciones = 0
total_secp = 0
secp_hits = []
hits_salphaseion = []
hits_p32 = []
hits_cosmic = []

secp_vistos = set()

for idx, b_cand in enumerate(candidatos_base):
    if (idx + 1) % 500 == 0 or (idx + 1) == len(candidatos_base):
        elapsed = time.time() - t0
        rate = total_evaluaciones / elapsed if elapsed > 0 else 0
        print(f"  Progreso: {idx + 1}/{len(candidatos_base)} candidatos | Ops OpenSSL: {total_evaluaciones} | Ops/s: {rate:.1f}")

    h_sha = hashlib.sha256(b_cand)
    hex_lower = h_sha.hexdigest().encode("ascii")
    hex_upper = hex_lower.upper()
    raw_digest = h_sha.digest()
    double_hex = hashlib.sha256(hex_lower).hexdigest().encode("ascii")

    passwords_eval = [
        ("sha256_hex_lower", hex_lower),
        ("sha256_hex_upper", hex_upper),
        ("sha256_raw_bytes", raw_digest),
        ("double_sha256_hex", double_hex),
        ("raw_text_direct", b_cand),
    ]

    # Comprobación SECP256K1 sobre buffers >= 32 bytes contra HALF y LUCY
    if len(b_cand) >= 32:
        for slice_cand in (b_cand[:32], b_cand[-32:], raw_digest):
            if slice_cand not in secp_vistos:
                secp_vistos.add(slice_cand)
                total_secp += 1
                hit_secp, name_secp = check_secp256k1_privkey(slice_cand)
                if hit_secp:
                    print(f"\n🔥🔥🔥 ¡¡¡SECP256K1 HIT DIRECTO: {name_secp}!!! 🔥🔥🔥")
                    secp_hits.append({"hit": name_secp, "source": b_cand[:64].hex()})

    for pw_type, pw_bytes in passwords_eval:
        for md in ("sha256", "md5"):
            for ct_name, ct_bytes in candados_eval.items():
                total_evaluaciones += 1
                res = evaluar_candidato_aes(ct_bytes, pw_bytes, md=md)
                if res and res["valid_pad"] and res["racha"] >= 16:
                    info = {
                        "cand_base": b_cand[:40].decode("utf-8", "ignore"),
                        "pw_type": pw_type,
                        "md": md,
                        "ct": ct_name,
                        "racha": res["racha"],
                        "pt_hex": res["pt_padded"][:32].hex()
                    }
                    if ct_name == "ct_salphaseion.txt":
                        print(f"\n🔥🔥🔥 ¡¡¡HIT EN SALPHASEION: racha={res['racha']}!!! 🔥🔥🔥")
                        hits_salphaseion.append(info)
                    elif ct_name == "ct_p32_trailing.txt":
                        print(f"\n🔥🔥🔥 ¡¡¡HIT EN P32_TRAILING: racha={res['racha']}!!! 🔥🔥🔥")
                        hits_p32.append(info)
                    elif ct_name == "ct_cosmic.txt":
                        print(f"\n🔥🔥🔥 ¡¡¡HIT EN COSMIC: racha={res['racha']}!!! 🔥🔥🔥")
                        hits_cosmic.append(info)

elapsed_total = time.time() - t0
rate_total = total_evaluaciones / elapsed_total if elapsed_total > 0 else 0

print("\n" + "=" * 80)
print("RESUMEN FINAL DE EJECUCIÓN (PASO 4.69)")
print("=" * 80)
print(f"Total candidatos base evaluados: {len(candidatos_base)}")
print(f"Total evaluaciones OpenSSL EVP:  {total_evaluaciones}")
print(f"Total evaluaciones SECP256K1:   {total_secp}")
print(f"SECP Hits directos:             {len(secp_hits)}")
print(f"Hits en ct_salphaseion.txt:     {len(hits_salphaseion)}")
print(f"Hits en ct_p32_trailing.txt:    {len(hits_p32)}")
print(f"Hits en ct_cosmic.txt:          {len(hits_cosmic)}")
print(f"Tiempo total:                   {elapsed_total:.2f} s ({rate_total:.1f} ops/s)")

# =============================================================================
# 4. PERSISTENCIA DE RESULTADOS
# =============================================================================
resultados_json = {
    "paso": "4.69",
    "descripcion": "Criptoanálisis de Simetría Romana 19=19, Gemelo 64B, Constante 3888 (MMMDCCCLXXXVIII) y Subcadena A 19B",
    "total_candidatos_base": len(candidatos_base),
    "total_evaluaciones_openssl": total_evaluaciones,
    "total_evaluaciones_secp": total_secp,
    "secp_hits_directos": len(secp_hits),
    "hits_salphaseion": len(hits_salphaseion),
    "hits_p32": len(hits_p32),
    "hits_cosmic": len(hits_cosmic),
    "detalle_secp_hits": secp_hits,
    "detalle_hits_salphaseion": hits_salphaseion,
    "detalle_hits_p32": hits_p32,
    "detalle_hits_cosmic": hits_cosmic,
    "tiempo_segundos": round(elapsed_total, 2)
}

output_path = BASE_DIR / "paso_4_69_results.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(resultados_json, f, indent=2)

print(f"\nResultados persistidos exitosamente en {output_path}")
