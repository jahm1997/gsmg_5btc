# -*- coding: utf-8 -*-
"""
Paso 4.70: Criptoanálisis de la Ecuación Maestra Dual 67 - 3 = 64:
- Yin: 91 - 24 (primos pi(91)=24) - 3 (puerta {1, 4, 21} = VIC) == 67 - 3 == 64 caracteres
- Yang: 86 - 19 (numerales romanos) - 3 ('GOO' antes de DESK) == 67 - 3 == 64 caracteres
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (96B OpenSSL AES-256-CBC, salt 3ab585348552415d) [GATE 2]
  - ct_p32_trailing.txt (96B OpenSSL AES-256-CBC, salt b45a5e3d827593ca) [GATE 1]
  - ct_cosmic.txt (1344B OpenSSL AES-256-CBC, salt 2d3f6fe06dc950e6) [GATE 4]

Controles positivos obligatorios:
  - Control 1: Phase 2 ("causality" -> SHA-256) -> racha=648 ASCII, valid_pad=True
  - Control 2: Phase 3.2 ("jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple" -> SHA-256) -> racha=447 ASCII, valid_pad=True
  - Control 3: Assert analítico de la Criba 91 - 24 - 3 = 67 - 3 = 64 (1-based y 0-based):
               * 24 primos en 1..91 y 67 no-primos (91 - 24 == 67)
               * {1, 4, 21} son todos no-primos; removerlos deja 64 índices (24 + 3 = 27 removidos == 21 + 6 = 27!)
               * Variante 0-based (0..90 sin primos y sin {1, 4, 21} -> 64 índices)
  - Control 4: Assert analítico de las Cadenas de 64 Caracteres extraídas por idx_yin_64_1b:
               * dbbi_64, m91_64, payload_64 (64 chars cada una) y 6 ciclos faed / faed_yang (64B)
  - Control 5: Assert analítico de la Simetría Dual con el lado Yang (86 - 19 - 3 == 67 - 3 == 64):
               * yang_norom_67 (len 67) y yang_norom_64 (len 64)
               * dbbi_nonprimes_67 (len 67) y m91_nonprimes_67 (len 67)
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
faed_str = bloques_json["faed"]
M91_str = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE".lower()

payload_91 = "".join(chr(ord('a') + (ord(dbbi_str[i]) - ord(M91_str[i])) % 26) for i in range(91)).upper()
tail_64 = payload_91[27:]
faed_yang = "".join(chr(ord('a') + (ord(faed_str[i]) - ord('a') + ord(M91_str[i % 91]) - ord('a')) % 26) for i in range(len(faed_str)))

# Control 3: Criba 91 - 24 - 3 = 67 - 3 = 64
def es_primo(n):
    if n < 2:
        return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0:
            return False
    return True

primes_91 = [p for p in range(1, 92) if es_primo(p)]
assert len(primes_91) == 24
non_primes_91 = [i for i in range(1, 92) if not es_primo(i)]
assert len(non_primes_91) == 67

gate_3 = (1, 4, 21)
assert all(g not in primes_91 for g in gate_3)

# 1-based:
idx_yin_64_1b = [i for i in non_primes_91 if i not in gate_3]
assert len(idx_yin_64_1b) == 64
assert 24 + 3 == 27  # 27 índices removidos == 21 (prefix) + 6 (YOUWON) = 27!

# 0-based:
primes_90_0b = [p for p in range(0, 91) if es_primo(p)]
assert len(primes_90_0b) == 24
non_primes_90_0b = [i for i in range(0, 91) if not es_primo(i)]
assert len(non_primes_90_0b) == 67
idx_yin_64_0b = [i for i in non_primes_90_0b if i not in (1, 4, 21)]
assert len(idx_yin_64_0b) == 64

print(f"  [CONTROL 3] Criba 91 - 24 - 3 = 67 - 3 = 64 verificada al 100%:")
print(f"    - pi(91) = 24 primos | 67 no-primos")
print(f"    - Puerta {{1, 4, 21}} estricta no-prima: 24 + 3 = 27 removidos == 21 + 6 = 27!")
print(f"    - idx_yin_64_1b (1-based): {len(idx_yin_64_1b)} índices exactos")
print(f"    - idx_yin_64_0b (0-based): {len(idx_yin_64_0b)} índices exactos")

# Control 4: Cadenas de 64 Caracteres extraídas por idx_yin_64_1b
dbbi_64 = "".join(dbbi_str[i - 1] for i in idx_yin_64_1b)
m91_64 = "".join(M91_str[i - 1] for i in idx_yin_64_1b).upper()
payload_64 = "".join(payload_91[i - 1] for i in idx_yin_64_1b)

assert len(dbbi_64) == 64
assert len(m91_64) == 64
assert len(payload_64) == 64
assert "YUWON" in payload_64
assert "DSK" in payload_64

print(f"  [CONTROL 4] Cadenas de 64 Caracteres extraídas verificadas al 100%:")
print(f"    - dbbi_64:    '{dbbi_64}' (64B)")
print(f"    - m91_64:     '{m91_64}' (64B)")
print(f"    - payload_64: '{payload_64}' (64B, preserva núcleos YUWON y DSK)")

# Control 5: Simetría Dual con Lado Yang (86 - 19 - 3 == 67 - 3 == 64)
ROMAN_U = {'I', 'V', 'X', 'L', 'C', 'D', 'M'}
yang_86 = faed_yang[90:176]
yang_83 = faed_yang[93:176]

yang_norom_67 = "".join(c for c in yang_86 if c.upper() not in ROMAN_U).upper()
yang_norom_64 = "".join(c for c in yang_83 if c.upper() not in ROMAN_U).upper()
dbbi_nonprimes_67 = "".join(dbbi_str[i - 1] for i in non_primes_91).upper()
m91_nonprimes_67 = "".join(M91_str[i - 1] for i in non_primes_91).upper()

assert len(yang_norom_67) == 67
assert len(yang_norom_64) == 64
assert len(dbbi_nonprimes_67) == 67
assert len(m91_nonprimes_67) == 67

print(f"  [CONTROL 5] Simetría Dual con Lado Yang (86 - 19 - 3 == 67 - 3 == 64) verificada al 100%:")
print(f"    - Yin:  91 - 24 primos = 67 no-primos -> 67 - 3 puerta = 64B")
print(f"    - Yang: 86 - 19 romanos = 67 no-romanos -> 67 - 3 'GOO' = 64B")
print(f"    - Isomorfismo estructural exacto 67=67 y 64=64 verificado")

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
print("2. CONSTRUCCIÓN DE CANDIDATOS: NUEVOS BLOQUES 64B, ACOPLAMIENTOS Y RECETA CÓSMICA")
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

# --- (A) Los Nuevos Bloques de 64 Bytes (Yin y Ciclos de Faed) ---
print("  [A] Construyendo bloques de 64 bytes y biparticiones de 32 bytes...")

blocks_64 = [
    ("dbbi_64", dbbi_64.upper()),
    ("m91_64", m91_64),
    ("payload_64", payload_64),
]

for k in range(3):
    f_chunk = faed_str[k * 91:(k + 1) * 91]
    fy_chunk = faed_yang[k * 91:(k + 1) * 91]
    blocks_64.append((f"faed_c_{k}", "".join(f_chunk[i - 1] for i in idx_yin_64_1b).upper()))
    blocks_64.append((f"faed_yang_c_{k}", "".join(fy_chunk[i - 1] for i in idx_yin_64_1b).upper()))

for name, s64 in blocks_64:
    registrar(s64)
    registrar(s64.lower())
    registrar(s64[::-1])
    # Bipartición en 32 bytes
    h1, h2 = s64[:32], s64[32:]
    registrar(h1)
    registrar(h1.lower())
    registrar(h2)
    registrar(h2.lower())
    registrar(f"{h1}\n{h2}")
    registrar(f"{h1}\nenter\n{h2}")
    registrar(f"{h1}DESK{h2}")

# --- (B) Acoplamientos Simétricos 64 <-> 64 y 67 <-> 67 ---
print("  [B] Construyendo acoplamientos modulares 64B y 67B...")

pairs_64 = [
    (payload_64, yang_norom_64),
    (dbbi_64.upper(), yang_norom_64),
    (m91_64, yang_norom_64),
    (tail_64, yang_norom_64),
]

for s1, s2 in pairs_64:
    add_m = "".join(chr((ord(s1[i]) - ord('A') + ord(s2[i]) - ord('A')) % 26 + ord('A')) for i in range(64))
    sub_m = "".join(chr((ord(s1[i]) - ord(s2[i])) % 26 + ord('A')) for i in range(64))
    registrar(add_m)
    registrar(sub_m)
    xor_b = bytes(a ^ b for a, b in zip(s1.encode("ascii"), s2.encode("ascii")))
    registrar(xor_b)
    registrar(xor_b.hex())

# Acoplamiento 67
add_67 = "".join(chr((ord(dbbi_nonprimes_67[i]) - ord('A') + ord(yang_norom_67[i]) - ord('A')) % 26 + ord('A')) for i in range(67))
sub_67 = "".join(chr((ord(dbbi_nonprimes_67[i]) - ord(yang_norom_67[i])) % 26 + ord('A')) for i in range(67))
registrar(add_67)
registrar(sub_67)

# --- (C) Conversión BigInt Decimal/Base-9 y Receta Cósmica ---
print("  [C] Construyendo conversiones BigInt e integrando en la Receta Cósmica...")

for src in (dbbi_64, "".join(dbbi_str[i - 1] for i in non_primes_91)):
    # Decimal
    val_dec = int("".join(str(ord(c) - ord('a') + 1) for c in src))
    h_dec = hex(val_dec)[2:]
    if len(h_dec) % 2 != 0:
        h_dec = "0" + h_dec
    try:
        registrar(bytes.fromhex(h_dec))
    except Exception:
        pass
    # Base 9
    val_b9 = int("".join(str(ord(c) - ord('a')) for c in src), 9)
    h_b9 = hex(val_b9)[2:]
    if len(h_b9) % 2 != 0:
        h_b9 = "0" + h_b9
    try:
        registrar(bytes.fromhex(h_b9))
    except Exception:
        pass

p1_opts = ["yellowblueprimes", payload_64[:32], dbbi_64[:32], "64", "67", "479484", "16203154"]
p2_opts = ["matrixsumlist", "6108766549978798108108736759668", "CIV"]
p3_opts = ["ciaobellao", "lastwordsbeforearchichoice"]
p4_opts = ["yinyang", "DESK", "GOODESK", "HANDY", "104", "42"]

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
print("RESUMEN FINAL DE EJECUCIÓN (PASO 4.70)")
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
    "paso": "4.70",
    "descripcion": "Criptoanálisis de Ecuación Dual 67 - 3 = 64 (Yin 91-24-3=64, Yang 86-19-3=64), Bloques 64B y Acoplamientos",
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

output_path = BASE_DIR / "paso_4_70_results.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(resultados_json, f, indent=2)

print(f"\nResultados persistidos exitosamente en {output_path}")
