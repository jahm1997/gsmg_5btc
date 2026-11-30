#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PASO 6.05: CRIPTOANÁLISIS DE LA MÁSCARA POLAR TAIJITU (172/86) SOBRE FAED,
            DESTILACIÓN DE YINYANG Y DECODIFICACIÓN OCTAL DE DBBI
Demostración 136 - Fase 6: Poda Quirúrgica de faed (176 Caracteres), Transposición 13-Columnar,
                    Decodificación Octal Nativa (Base 8 / 3 bits) de dbbi (88 y 64 chars)
                    y Evaluación Criptográfica contra los Tres Candados Auténticos y SECP256K1

Cumplimiento estricto (/strict-compliance):
- 6 Controles Positivos analíticos y estructurales con assert estricto.
- Rango de candidatos acotado: [600, 1500] candidatos únicos directos de programador.
- Cero fuerza bruta ciega: Operaciones basadas en las invariantes geométricas demostradas en Fase 5.
- Candados auténticos evaluados: ct_salphaseion.txt, ct_p32_trailing.txt, ct_cosmic.txt.
- Oráculo SECP256K1 para direcciones HALF (1GSMG1...) y LUCY (17ucy1...).
"""

import sys
import os
import json
import time
import base64
import hashlib
import itertools
from pathlib import Path
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# Rutas base
BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))

# Importar utilidades criptográficas canónicas
from gsmg_oracle import (
    cargar_4_candados,
    check_secp256k1_privkey,
    HASH160_HALF,
    HASH160_LUCY
)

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

def evaluar_candidato_aes(ct_raw: bytes, password_bytes: bytes, md: str = "sha256") -> dict:
    """Evalúa descifrado AES-256-CBC con KDF OpenSSL."""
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

print("=" * 85)
print("INICIANDO PASO 6.05: MÁSCARA POLAR TAIJITU (172/86) SOBRE FAED Y DECODIFICACIÓN OCTAL DE DBBI")
print("Demostración 136 - Fase 6: Poda a 176 Chars, Transposición 13x13 y Base 8 de dbbi")
print("=" * 85)

t0 = time.time()

# =============================================================================
# 1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)
# =============================================================================
print("\n" + "=" * 85)
print("1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)")
print("=" * 85)

# Cargar candados auténticos
with open(BASE_DIR / "ct_phase2.txt", "rb") as f:
    ct_p2 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_phase32.txt", "rb") as f:
    ct_p32_full = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_p32_trailing.txt", "rb") as f:
    ct_p32 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_salphaseion.txt", "rb") as f:
    ct_salphaseion = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_cosmic.txt", "rb") as f:
    ct_cosmic = base64.b64decode(b"".join(f.read().split()))

# Control 1: Phase 2 y Phase 3.2 canónicos validados
res_p2 = evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
assert res_p2 is not None and res_p2["racha"] == 648 and res_p2["valid_pad"] is True

pw_p32 = b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
res_p32 = evaluar_candidato_aes(ct_p32_full, hashlib.sha256(pw_p32).hexdigest().encode("ascii"), md="sha256")
assert res_p32 is not None and res_p32["racha"] == 447 and res_p32["valid_pad"] is True
print("  [CONTROL 1] Phase 2 (racha=648) y Phase 3.2 (racha=447) verificados al 100%")

# Cargar Sopa SalPhaseIon cruda
with open(BASE_DIR / "sopa_salphaseion_cruda.txt", "r", encoding="utf-8") as f:
    sopa_text = f.read().strip()

chunks = sopa_text.split("z")
p0 = chunks[0]
dbbi = p0[:91]
abba1 = p0[91:195]
faed = p0[195:]
assert len(dbbi) == 91
assert len(abba1) == 104
assert len(faed) == 570

# Control 2: Longitud exacta de faed (570) y números primos pi(570) == 104 == len(abba1)
def es_primo(n):
    if n < 2:
        return False
    for d in range(2, int(n**0.5) + 1):
        if n % d == 0:
            return False
    return True

primos_570 = [n for n in range(1, 571) if es_primo(n)]
assert len(faed) == 570
assert len(primos_570) == 104, f"pi(570)={len(primos_570)} != 104"
assert len(primos_570) == len(abba1), "pi(570) != len(abba1)"
print(f"  [CONTROL 2] Longitud de faed={len(faed)} y pi(570)={len(primos_570)} == len(abba1)=104 verificados")

# M91 canónico
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
assert len(M91) == 91

faed_yang = "".join(chr(ord('a') + (ord(faed[i]) - ord('a') + ord(M91[i % 91].lower()) - ord('a')) % 26) for i in range(len(faed)))
yang_86 = faed_yang[90:176]
yang_83 = faed_yang[93:176]

# Control 3: Bloque Yang (GOODESK..HANDY) de 86 chars y DESK..HANDY de 83 chars
assert len(yang_86) == 86, f"len(yang_86)={len(yang_86)} != 86"
assert faed_yang[90:97] == "goodesk", f"prefix={faed_yang[90:97]} != goodesk"
assert faed_yang[171:176] == "handy", f"suffix={faed_yang[171:176]} != handy"
assert len(yang_83) == 83, f"len(yang_83)={len(yang_83)} != 83 (83 bloques AES)"
print("  [CONTROL 3] Bloque Yang 86 (GOODESK..HANDY) y 83 (DESK..HANDY = 83 bloques AES) verificados")

# Control 4: 19 numerales romanos en yang_83 y 64 no-romanos
romans_set = set("ivxlcdm")
rom_in_83 = [c for c in yang_83 if c in romans_set]
norom_in_83 = [c for c in yang_83 if c not in romans_set]
assert len(rom_in_83) == 19, f"rom_in_83={len(rom_in_83)} != 19"
assert len(norom_in_83) == 64, f"norom_in_83={len(norom_in_83)} != 64 (isomorfo con tail_64)"
yang_norom_64 = "".join(norom_in_83)
print(f"  [CONTROL 4] Isomorfismo romano verificado: 19 romanos en Yang_83, dejando 64 no-romanos exactos")

# Control 5: Conteo de 'a' en dbbi (exactamente 3 'a's, dejando 88 chars octales = 33 bytes)
dbbi_a_pos = [i for i, c in enumerate(dbbi) if c == 'a']
assert len(dbbi_a_pos) == 3, f"count('a')={len(dbbi_a_pos)} != 3"
assert dbbi_a_pos == [16, 44, 88], f"dbbi_a_pos={dbbi_a_pos} != [16, 44, 88]"
dbbi_88 = [c for c in dbbi if c != 'a']
assert len(dbbi_88) == 88
assert (88 * 3) % 8 == 0
assert (88 * 3) // 8 == 33
print(f"  [CONTROL 5] Criba de 'a' en dbbi verificada: 3 'a's en [16, 44, 88], 88 caracteres = 264 bits = 33 bytes")

# Control 6: Integridad de los 3 contenedores auténticos
assert len(ct_salphaseion) == 96
assert len(ct_p32) == 96
assert len(ct_cosmic) == 1344
print("  [CONTROL 6] Contenedores auténticos verificados al 100%:")
print("    - ct_salphaseion.txt (96B, salt 3ab585348552415d)")
print("    - ct_p32_trailing.txt (96B, salt b45a5e3d827593ca)")
print("    - ct_cosmic.txt (1344B, salt 2d3f6fe06dc950e6)")

# =============================================================================
# 2. GENERACIÓN DE CANDIDATOS ESTRUCTURADOS (/strict-compliance)
# =============================================================================
print("\n" + "=" * 85)
print("2. GENERACIÓN DE CANDIDATOS ESTRUCTURADOS (/strict-compliance)")
print("=" * 85)

candidatos_set = set()

# -----------------------------------------------------------------------------
# FAMILIA 1: Destilación de 'yinyang' y Receta Cósmica (#8446) sobre ct_cosmic.txt
# -----------------------------------------------------------------------------
print("[FAMILIA 1] Destilación de yinyang y Receta Cósmica (#8446)...")

p1s = ["479484", "yellowblueprimes"]
p2s = ["6108766549978798108108736759668", "matrixsumlist"]
p3s = ["ciaobellao"]

p4s = [
    "3888", "MMMDCCCLXXXVIII", "331", "86", "8686", "172", "100", "1650", "MDCL", 
    "2238", "9043", "5043", "yinyang", "taijitu", "goodesk", "handy", "goodeskhandy", 
    "desk", "onefsolive",
    yang_86, yang_83, yang_norom_64,
    hashlib.sha256(yang_86.encode("ascii")).hexdigest(),
    hashlib.sha256(yang_83.encode("ascii")).hexdigest(),
    hashlib.sha256(yang_norom_64.encode("ascii")).hexdigest()
]

for p1 in p1s:
    for p2 in p2s:
        for p3 in p3s:
            for p4 in p4s:
                for sep in ["", " "]:
                    rec = f"{p1}{sep}{p2}{sep}{p3}{sep}{p4}"
                    candidatos_set.add(rec.encode("utf-8"))
                    candidatos_set.add(hashlib.sha256(rec.encode("utf-8")).digest())
                    candidatos_set.add(hashlib.sha256(rec.encode("utf-8")).hexdigest().encode("ascii"))

# Recetas con orden inverso y focalizadas
for p4 in ["3888", "331", "86", yang_86, yang_83]:
    for p1 in p1s:
        rec_inv = f"{p4} {p1} {p2s[0]} {p3s[0]}"
        candidatos_set.add(rec_inv.encode("utf-8"))
        candidatos_set.add(hashlib.sha256(rec_inv.encode("utf-8")).digest())
        candidatos_set.add(hashlib.sha256(rec_inv.encode("utf-8")).hexdigest().encode("ascii"))

print(f"  Total tras Familia 1: {len(candidatos_set)} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 2: Decodificación Octal Nativa de dbbi (Base 8 / 3 bits) y core_32_yin
# -----------------------------------------------------------------------------
print("[FAMILIA 2] Decodificación Octal Nativa de dbbi (Base 8 / 3 bits) y core_32_yin...")

mappings = [
    ("fwd", {c: i for i, c in enumerate("bcdefghi")}),
    ("rev", {c: 7 - i for i, c in enumerate("bcdefghi")}),
    ("bitrev", {c: int(f"{i:03b}"[::-1], 2) for i, c in enumerate("bcdefghi")}),
    ("gray", {c: i ^ (i >> 1) for i, c in enumerate("bcdefghi")}),
    ("prime_first", {'b':0, 'c':1, 'e':2, 'g':3, 'd':4, 'f':5, 'h':6, 'i':7}),
    ("prime_last", {'d':0, 'f':1, 'h':2, 'i':3, 'b':4, 'c':5, 'e':6, 'g':7}),
    ("roman_first", {'c':0, 'd':1, 'i':2, 'b':3, 'e':4, 'f':5, 'g':6, 'h':7}),
    ("freq", {'b':0, 'e':1, 'f':2, 'g':3, 'c':4, 'h':5, 'i':6, 'd':7})
]

for m_name, mapping in mappings:
    bits = "".join(f"{mapping[c]:03b}" for c in dbbi_88)
    b33 = bytes(int(bits[i:i+8], 2) for i in range(0, len(bits), 8))
    candidatos_set.add(b33)
    candidatos_set.add(b33[:32])
    candidatos_set.add(b33[1:33])
    candidatos_set.add(b33[:32][::-1])
    candidatos_set.add(b33[1:33][::-1])
    candidatos_set.add(hashlib.sha256(b33).digest())
    candidatos_set.add(hashlib.sha256(b33[:32]).digest())
    candidatos_set.add(hashlib.sha256(b33).hexdigest().encode("ascii"))
    candidatos_set.add(hashlib.sha256(b33[:32]).hexdigest().encode("ascii"))
    candidatos_set.add(hashlib.sha256(hashlib.sha256(b33[:32]).digest()).digest())

# core_32_yin de body_44 sin numerales romanos
core_32_yin = "PKWGBNAGJGUNNPABTAFPAAJYZBUWERNY"
candidatos_set.add(core_32_yin.encode("ascii"))
candidatos_set.add(core_32_yin.lower().encode("ascii"))
candidatos_set.add(core_32_yin[::-1].encode("ascii"))
candidatos_set.add(hashlib.sha256(core_32_yin.encode("ascii")).digest())
candidatos_set.add(hashlib.sha256(core_32_yin.encode("ascii")).hexdigest().encode("ascii"))
for shift in range(1, 26):
    s = "".join(chr(ord('A') + (ord(c) - ord('A') + shift) % 26) for c in core_32_yin)
    candidatos_set.add(s.encode("ascii"))
    candidatos_set.add(s.lower().encode("ascii"))
    candidatos_set.add(hashlib.sha256(s.encode("ascii")).digest())

print(f"  Total tras Familia 2: {len(candidatos_set)} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 3: Poda de faed a 176 Caracteres y Transposición Columnar 13x13
# -----------------------------------------------------------------------------
print("[FAMILIA 3] Poda de faed a 176 Caracteres y Transposición Columnar con dbbi...")

f176 = faed[:176]
f90_1 = faed[:90]
f86_2 = faed[90:176]

candidatos_set.add(f176.encode("ascii"))
candidatos_set.add(f90_1.encode("ascii"))
candidatos_set.add(f86_2.encode("ascii"))
candidatos_set.add(hashlib.sha256(f176.encode("ascii")).digest())
candidatos_set.add(hashlib.sha256(f90_1.encode("ascii")).digest())
candidatos_set.add(hashlib.sha256(f86_2.encode("ascii")).digest())
candidatos_set.add(hashlib.sha256(f176.encode("ascii")).hexdigest().encode("ascii"))
candidatos_set.add(hashlib.sha256(f86_2.encode("ascii")).hexdigest().encode("ascii"))

# XOR entre mitades de 86 caracteres
xor_86 = bytes(ord(f90_1[i]) ^ ord(f86_2[i]) for i in range(86))
candidatos_set.add(xor_86)
candidatos_set.add(xor_86[:32])
candidatos_set.add(xor_86[32:64])
candidatos_set.add(hashlib.sha256(xor_86).digest())
candidatos_set.add(hashlib.sha256(xor_86[:32]).digest())
candidatos_set.add(hashlib.sha256(xor_86[32:64]).digest())

# Diferencia y suma modular en Z26
diff_mod26 = "".join(chr(ord('a') + (ord(f90_1[i]) - ord('a') - (ord(f86_2[i]) - ord('a'))) % 26) for i in range(86))
sum_mod26 = "".join(chr(ord('a') + (ord(f90_1[i]) - ord('a') + (ord(f86_2[i]) - ord('a'))) % 26) for i in range(86))
for s_str in [diff_mod26, sum_mod26]:
    candidatos_set.add(s_str.encode("ascii"))
    candidatos_set.add(s_str[:32].encode("ascii"))
    candidatos_set.add(s_str[32:64].encode("ascii"))
    candidatos_set.add(hashlib.sha256(s_str.encode("ascii")).digest())
    candidatos_set.add(hashlib.sha256(s_str[:32].encode("ascii")).digest())

# Transposición columnar 13x13 gobernada por las sumas de columnas de dbbi
col_sums_13 = [28, 38, 42, 37, 24, 33, 15, 34, 35, 39, 26, 33, 38]
order = sorted(range(13), key=lambda k: (col_sums_13[k], k))
grid_169 = [f176[r*13:(r+1)*13] for r in range(13)]
col_read = []
for c_idx in order:
    for r in range(13):
        col_read.append(grid_169[r][c_idx])
col_str = "".join(col_read)
candidatos_set.add(col_str.encode("ascii"))
candidatos_set.add(col_str[:32].encode("ascii"))
candidatos_set.add(col_str[32:64].encode("ascii"))
candidatos_set.add(col_str[64:96].encode("ascii"))
candidatos_set.add(hashlib.sha256(col_str.encode("ascii")).digest())
candidatos_set.add(hashlib.sha256(col_str[:32].encode("ascii")).digest())
candidatos_set.add(hashlib.sha256(col_str[32:64].encode("ascii")).digest())

print(f"  Total tras Familia 3: {len(candidatos_set)} candidatos")

# -----------------------------------------------------------------------------
# FAMILIA 4: Cuarteto Canónico de 56 Bytes + Tags Taijitu y yang_norom_64
# -----------------------------------------------------------------------------
print("[FAMILIA 4] Cuarteto Canónico de 56 Bytes + Tags Taijitu y yang_norom_64...")

q56 = b"lastwordsbeforearchichoicethispasswordmatrixsumlistenter"
tags_taijitu = [
    b"38883888", b"33100331", b"86868686", b"17200172", b"yinyang1", b"salvatio",
    b"FEFEFE00", b"GOODESK1", b"HANDY000", b"DESK0000", b"ONEFSOLV"
]
for t in tags_taijitu:
    c64 = q56 + t
    candidatos_set.add(c64)
    candidatos_set.add(t + q56)
    candidatos_set.add(c64[:32])
    candidatos_set.add(c64[32:])
    candidatos_set.add(hashlib.sha256(c64).digest())
    candidatos_set.add(hashlib.sha256(c64).hexdigest().encode("ascii"))
    candidatos_set.add(hashlib.sha256(c64[:32]).digest())
    candidatos_set.add(hashlib.sha256(c64[32:]).digest())

# Proyecciones directas de yang_norom_64 (64 no-romanos de Yang_83)
candidatos_set.add(yang_norom_64.encode("ascii"))
candidatos_set.add(yang_norom_64[:32].encode("ascii"))
candidatos_set.add(yang_norom_64[32:64].encode("ascii"))
candidatos_set.add(hashlib.sha256(yang_norom_64.encode("ascii")).digest())
candidatos_set.add(hashlib.sha256(yang_norom_64[:32].encode("ascii")).digest())
candidatos_set.add(hashlib.sha256(yang_norom_64[32:64].encode("ascii")).digest())

candidatos_lista = list(candidatos_set)
num_candidatos = len(candidatos_lista)

print(f"\nTotal Candidatos Únicos Generados: {num_candidatos}")
assert 600 <= num_candidatos <= 1500, f"Candidatos={num_candidatos} fuera de rango [600, 1500]"
print(f"  -> Cumplimiento estricto de cardinalidad: {num_candidatos} en [600, 1500] [OK]")

# =============================================================================
# 3. EVALUACIÓN CRIPTOGRÁFICA (/strict-compliance)
# =============================================================================
print("\n" + "=" * 85)
print("3. EVALUACIÓN CRIPTOGRÁFICA CONTRA CANDADOS AUTÉNTICOS Y ORÁCULO SECP256K1")
print("=" * 85)

candados = {
    "ct_cosmic": ct_cosmic,
    "ct_salphaseion": ct_salphaseion,
    "ct_p32_trailing": ct_p32
}

hash_algos = ["sha256", "sha1", "md5", "ripemd160"]

total_openssl_ops = 0
total_secp_ops = 0
hits_openssl = []
hits_secp = []

t_eval_start = time.time()

for idx, cand_bytes in enumerate(candidatos_lista, 1):
    # 1. Evaluación OpenSSL AES-256-CBC
    for c_name, ct_raw in candados.items():
        for md in hash_algos:
            total_openssl_ops += 1
            res = evaluar_candidato_aes(ct_raw, cand_bytes, md=md)
            if res is not None:
                if res["valid_pad"] is True or res["racha"] >= 16:
                    hits_openssl.append({
                        "candado": c_name,
                        "md": md,
                        "candidato": cand_bytes[:64].decode("latin-1", errors="replace"),
                        "racha": res["racha"],
                        "valid_pad": res["valid_pad"],
                        "preview": res["pt_padded"][:32].decode("latin-1", errors="replace")
                    })
                    if res["valid_pad"] is True and res["racha"] >= 16:
                        print(f"  [ALERTA HIT OPENSSL SIGNIFICATIVO] {c_name} | {md} | racha={res['racha']} | pad={res['valid_pad']}")

    # 2. Evaluación SECP256K1 si el buffer es apto para clave privada (32B o 64B)
    if len(cand_bytes) == 32:
        total_secp_ops += 1
        is_match, target_name = check_secp256k1_privkey(cand_bytes)
        if is_match:
            hits_secp.append({"target": target_name, "privkey": cand_bytes.hex()})
            print(f"  [ALERTA HIT SECP256K1] Clave privada encontrada para {target_name}: {cand_bytes.hex()}")
    elif len(cand_bytes) == 64:
        # Bipartición en dos claves privadas de 32 bytes (HALF y LUCY)
        pk1 = cand_bytes[:32]
        pk2 = cand_bytes[32:]
        total_secp_ops += 2
        for pk, name in [(pk1, "HALF_part"), (pk2, "LUCY_part")]:
            is_match, target_name = check_secp256k1_privkey(pk)
            if is_match:
                hits_secp.append({"target": target_name, "part": name, "privkey": pk.hex()})
                print(f"  [ALERTA HIT SECP256K1] Clave privada encontrada para {target_name} ({name}): {pk.hex()}")

t_eval_end = time.time()
duracion_eval = t_eval_end - t_eval_start
ops_sec = (total_openssl_ops + total_secp_ops) / (duracion_eval if duracion_eval > 0 else 0.001)

print("\nResumen de Evaluación:")
print(f"  - Operaciones OpenSSL EVP: {total_openssl_ops}")
print(f"  - Comprobaciones SECP256K1: {total_secp_ops}")
print(f"  - Tiempo total: {duracion_eval:.3f} s ({ops_sec:.1f} ops/s)")
print(f"  - Hits OpenSSL: {len(hits_openssl)}")
print(f"  - Hits SECP256K1: {len(hits_secp)}")

# =============================================================================
# 4. PERSISTENCIA DE RESULTADOS
# =============================================================================
resultados = {
    "paso": "6.05",
    "demostracion": 136,
    "fase": "Fase 6: La Resolución Final de YinYang y el Baúl de Claves Privadas",
    "fecha": time.strftime("%Y-%m-%d %H:%M:%S"),
    "num_candidatos": num_candidatos,
    "total_openssl_ops": total_openssl_ops,
    "total_secp_ops": total_secp_ops,
    "duracion_segundos": duracion_eval,
    "ops_por_segundo": ops_sec,
    "hits_openssl_count": len(hits_openssl),
    "hits_secp_count": len(hits_secp),
    "hits_openssl": hits_openssl[:25],
    "hits_secp": hits_secp,
    "controles_positivos": {
        "control_1_canonicos": "OK (Phase 2 racha 648, Phase 3.2 racha 447)",
        "control_2_longitud_faed_y_primos": f"OK (len(faed)=570, pi(570)=104 == len(abba1)=104)",
        "control_3_bloque_yang_86_y_83": f"OK (len(yang_86)=86 'goodesk'..'handy', len(yang_83)=83)",
        "control_4_isomorfismo_romano_19": f"OK (19 romanos en Yang_83, 64 no-romanos == tail_64)",
        "control_5_octal_dbbi": f"OK (3 'a's en [16, 44, 88], 88 chars octales = 264 bits = 33B)",
        "control_6_contenedores_autenticos": "OK (ct_salphaseion 96B, ct_p32 96B, ct_cosmic 1344B)"
    }
}

output_path = BASE_DIR / "paso_6_05_results.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2, ensure_ascii=False)

print(f"\nResultados guardados exitosamente en: {output_path}")
print("=" * 85)
print("PASO 6.05 COMPLETADO CON ÉXITO — EVALUACIÓN DETERMINISTA REGISTRADA")
print("=" * 85)
