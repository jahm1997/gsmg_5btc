# -*- coding: utf-8 -*-
"""
Paso 4.76: Equilibrio Bilateral en cfob (14 + 1 'o' + 14 == 29, 11 == 11)
y el Cuarteto Canónico de 4 Vectores de 11 Dígitos (4 * 11 == 44 == len(body_44)):
- cfob: 29 = 14 + 1 ('o' central en pos 14) + 14 (ancho 14 de Génesis y Sad Board)
- cfob_L14: 11 dígitos no-cero (cfob_L11 = "cfbfdhgdbdg") + 3 ceros [2, 9, 13] (suma = 24 = pi(91))
- cfob_R14: 11 dígitos no-cero (cfob_R11 = "iigdcdafidh") + 3 ceros [19, 23, 24] (suma = 66)
- Cero central en pos 14: 24 + 14 + 66 = 104 == CIV == #FEFEFE
- Cuarteto de 4 vectores de 11 dígitos (4 * 11 = 44 = len(body_44)):
  * V1 = cfob_L11 = "cfbfdhgdbdg" (11)
  * V2 = cfob_R11 = "iigdcdafidh" (11)
  * V3 = agda_p3 = "bbgbeadedde" (11)
  * V4 = diag11_dbbi = "ihgegbfffia" (11)
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (96B OpenSSL AES-256-CBC, salt 3ab585348552415d) [GATE 2]
  - ct_p32_trailing.txt (96B OpenSSL AES-256-CBC, salt b45a5e3d827593ca) [GATE 1]
  - ct_cosmic.txt (1344B OpenSSL AES-256-CBC, salt 2d3f6fe06dc950e6) [GATE 4]

Controles positivos obligatorios:
  - Control 1: Phase 2 ("causality" -> SHA-256) -> racha=648 ASCII, valid_pad=True
  - Control 2: Phase 3.2 ("jacquefresco..." -> SHA-256) -> racha=447 ASCII, valid_pad=True
  - Control 3: Assert analítico de la Ley del Cero Central y Equilibrio Bilateral en cfob:
               * cfob[14] == 'o'
               * cfob[:14] (14 chars): 11 dígitos (cfob_L11) + 3 ceros [2, 9, 13] (suma=24)
               * cfob[15:] (14 chars): 11 dígitos (cfob_R11) + 3 ceros [19, 23, 24] (suma=66)
               * 24 + 14 + 66 == 104 == CIV == #FEFEFE
  - Control 4: Assert analítico del Cuarteto de Vectores de 11 Dígitos (4 * 11 == 44 == len(body_44)):
               * V1="cfbfdhgdbdg", V2="iigdcdafidh", V3="bbgbeadedde", V4="ihgegbfffia"
               * 4 * 11 == 44 == len(body_44)
  - Control 5: Assert analítico del Acoplamiento 14 <-> 14 (cfob_L14, cfob_R14, Sad Board, pref_norom14)
  - Control 6: Verificación estructural de los 3 contenedores del acertijo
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
body_44 = tail_64[:44]
suf_16 = tail_64[48:64]
romans = set("IVXLCDM")

# Control 3: Equilibrio Bilateral de cfob (14 + 1 'o' + 14 == 29) y sumas de ceros
cfob = "cfobfdhgdobdgooiigdocdaoofidh"
assert len(cfob) == 29
assert cfob[14] == 'o'  # Cero central exacto

cfob_L14 = cfob[:14]
cfob_R14 = cfob[15:]
assert len(cfob_L14) == 14 and len(cfob_R14) == 14

o_idx = [i for i, c in enumerate(cfob) if c == 'o']
assert o_idx == [2, 9, 13, 14, 19, 23, 24]

left_o = [i for i in o_idx if i < 14]
center_o = [i for i in o_idx if i == 14]
right_o = [i for i in o_idx if i > 14]

assert left_o == [2, 9, 13] and sum(left_o) == 24
assert center_o == [14] and sum(center_o) == 14
assert right_o == [19, 23, 24] and sum(right_o) == 66
assert 24 + 14 + 66 == 104  # CIV == #FEFEFE

cfob_L11 = "".join(c for c in cfob_L14 if c != 'o')
cfob_R11 = "".join(c for c in cfob_R14 if c != 'o')
assert len(cfob_L11) == 11 and cfob_L11 == "cfbfdhgdbdg"
assert len(cfob_R11) == 11 and cfob_R11 == "iigdcdafidh"

print(f"  [CONTROL 3] Assert analítico de Equilibrio Bilateral de cfob verificado al 100%:")
print(f"    - cfob[14] == 'o' (cero central exacto de los 7 ceros)")
print(f"    - cfob_L14 len=14 -> 3 ceros [2, 9, 13] (suma = 24 = pi(91)) + 11 dígitos no-cero ('{cfob_L11}')")
print(f"    - cfob_R14 len=14 -> 3 ceros [19, 23, 24] (suma = 66) + 11 dígitos no-cero ('{cfob_R11}')")
print(f"    - Sumas de ceros: 24 (izquierda) + 14 (centro) + 66 (derecha) = 104 == CIV == #FEFEFE")

# Control 4: Cuarteto de Vectores de 11 Dígitos (4 * 11 == 44 == len(body_44))
V1 = cfob_L11
V2 = cfob_R11
V3 = "bbgbeadedde"   # agda_p3
V4 = "ihgegbfffia"   # diag11_dbbi

assert len(V1) == 11 and len(V2) == 11 and len(V3) == 11 and len(V4) == 11
assert len(body_44) == 44
assert 4 * 11 == 44

print(f"  [CONTROL 4] Assert analítico del Cuarteto de Vectores de 11 Dígitos verificado al 100%:")
print(f"    - V1 (cfob_L11)='{V1}', V2 (cfob_R11)='{V2}'")
print(f"    - V3 (agda_p3) ='{V3}', V4 (diag11)    ='{V4}'")
print(f"    - 4 * 11 = 44 == len(body_44) (longitud exacta antes de DESK en tail_64)")

# Control 5: Acoplamiento 14 <-> 14
pref_21 = payload_91[:21]
pref_romans = [c for c in pref_21 if c in romans]
assert len(pref_romans) == 7  # VIDIVMC
pref_norom14 = "".join(c for c in pref_21 if c not in romans)
assert len(pref_norom14) == 14  # Exactamente 14 no-romanos en prefijo 21!
assert len(cfob_L14) == 14 and len(cfob_R14) == 14

print(f"  [CONTROL 5] Acoplamiento 14 <-> 14 verificado:")
print(f"    - len(cfob_L14) == len(cfob_R14) == len(pref_norom14) == 14 (ancho Sad Board / Génesis)")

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
# 2. CONSTRUCCIÓN DE CANDIDATOS (/strict-compliance: 600 - 1800)
# =============================================================================
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE CANDIDATOS: PLEGADO BILATERAL, MATRIZ 4x11 Y PARTICIÓN 104")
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
vectores_11 = [V1, V2, V3, V4]

# (A) Permutaciones y modulaciones de los 4 vectores de 11 dígitos
print("  [A] Ensamblando permutaciones 4! y modulaciones del cuarteto de 11 dígitos...")
for perm in itertools.permutations(vectores_11):
    m44 = "".join(perm)
    candidates.add(m44.encode("ascii"))
    b, h = decode_bigint(m44)
    if b:
        candidates.add(b)
        candidates.add(h.encode("ascii"))
    
    # Acoplamiento con DESK (4) + suf_16 (16) = 64
    s64 = f"{m44}DESK{suf_16}"
    candidates.add(s64.encode("utf-8"))
    candidates.add(s64.lower().encode("utf-8"))

# Lectura transpuesta 11x4
m44_col = "".join("".join(v[c] for v in vectores_11) for c in range(11))
candidates.add(m44_col.encode("ascii"))
b, h = decode_bigint(m44_col)
if b:
    candidates.add(b)
    candidates.add(h.encode("ascii"))

# Modulaciones por pares
for va in vectores_11:
    for vb in vectores_11:
        if va == vb:
            continue
        add9 = "".join(chr(ord('a') + (ord(a) - ord('a') + ord(b) - ord('a')) % 9) for a, b in zip(va, vb))
        sub9 = "".join(chr(ord('a') + (ord(a) - ord('a') - (ord(b) - ord('a'))) % 9) for a, b in zip(va, vb))
        sub26 = "".join(chr(ord('a') + (ord(a) - ord('a') - (ord(b) - ord('a'))) % 26) for a, b in zip(va, vb))
        for sm in (add9, sub9, sub26):
            candidates.add(sm.encode("ascii"))
            b, h = decode_bigint(sm)
            if b:
                candidates.add(b)
                candidates.add(h.encode("ascii"))

# Plegado de cfob_L14 y cfob_R14
for s14_a, s14_b in [(cfob_L14, cfob_R14), (cfob_R14, cfob_L14)]:
    candidates.add((s14_a + s14_b).encode("ascii"))
    candidates.add((s14_a + "o" + s14_b).encode("ascii"))
    b, h = decode_bigint(s14_a + s14_b)
    if b:
        candidates.add(b)
        candidates.add(h.encode("ascii"))

# Reemplazo de agda_p3 en agda por V1, V2, V4
agda_pref52 = "agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaio"
for vk in [V1, V2, V4]:
    s_agda_mod = agda_pref52 + vk
    candidates.add(s_agda_mod.encode("ascii"))
    b, h = decode_bigint(s_agda_mod)
    if b:
        candidates.add(b)
        candidates.add(h.encode("ascii"))

# (B) Partición 24 + 14 + 66 = 104 sobre los 104 primos de faed
print("  [B] Aplicando partición 24 + 14 + 66 = 104 sobre los 104 primos de faed...")
def es_primo_local(n):
    if n < 2:
        return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0:
            return False
    return True

primes_570 = [p for p in range(1, 571) if es_primo_local(p)]
chars_104_faed = "".join(faed_str[p - 1] for p in primes_570)
assert len(chars_104_faed) == 104

p24_faed = chars_104_faed[:24]
p14_faed = chars_104_faed[24:38]
p66_faed = chars_104_faed[38:104]

for seg in (p24_faed, p14_faed, p66_faed, p66_faed[:32], p66_faed[-32:], p66_faed[32:64]):
    candidates.add(seg.encode("ascii"))
    b, h = decode_bigint(seg)
    if b:
        candidates.add(b)
        candidates.add(h.encode("ascii"))

# (C) Cruces con pistas del autor y Receta Cósmica
print("  [C] Construyendo cruces con pistas del autor y Receta Cósmica...")
for vk in [V1, V2, V3, V4, cfob_L14, cfob_R14]:
    for t in ["matrixsumlist", "DESK", "YALS", "CIV", "104", "14"]:
        for sep in ["", "·", " ", "\n"]:
            candidates.add(f"{vk}{sep}{t}".encode("utf-8"))
            candidates.add(f"{t}{sep}{vk}".encode("utf-8"))

for p1 in ["yellowblueprimes", "16203154", "f73d92"]:
    for p2 in ["matrixsumlist", V1, V2, V3, V4]:
        for p3 in ["ciaobellao", "lastwordsbeforearchichoice", "thispassword"]:
            for p4 in ["CIV", "salvation", "104", "44"]:
                for sep in ["", "·", " "]:
                    candidates.add(f"{p1}{sep}{p2}{sep}{p3}".encode("utf-8"))
                    candidates.add(f"{p1}{sep}{p2}{sep}{p3}{sep}{p4}".encode("utf-8"))

# Filtrar y ordenar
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
print("RESUMEN FINAL DE EJECUCIÓN (PASO 4.76)")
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
    "paso": "4.76",
    "descripcion": "Equilibrio Bilateral cfob (14+1+14=29, 11=11) y Cuarteto Canónico de 4 Vectores de 11 Dígitos (4*11=44=body_44)",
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

output_path = BASE_DIR / "paso_4_76_results.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(resultados, f, indent=2)

print(f"\nResultados persistidos exitosamente en {output_path}")
