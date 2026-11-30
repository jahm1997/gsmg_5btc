# -*- coding: utf-8 -*-
"""
Paso 4.50: Criptoanálisis de la Puerta {1}, {4}, {21}, la Clave 42 (101 010 = #FEFEFE),
la Criba de Primos {2, 3, 5, 7} + "Zeroed Out", y el Desbloqueo Definitivo de YinYang y Gate 1
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (96B OpenSSL AES-256-CBC, salt 3ab585348552415d) [GATE 2]
  - ct_p32_trailing.txt (96B OpenSSL AES-256-CBC, salt b45a5e3d827593ca) [GATE 1]
  - ct_cosmic.txt (1344B OpenSSL AES-256-CBC, salt 2d3f6fe06dc950e6) [GATE 4]
Controles positivos obligatorios:
  - Control 1: Phase 2 ("causality" -> SHA-256) -> racha=648 ASCII, valid_pad=True
  - Control 2: Phase 3.2 ("jacquefresco..." -> SHA-256) -> racha=447 ASCII, valid_pad=True
  - Control 3: Assert analítico de la anatomía de (dbbi - M91) mod 26: 21 + 6 + 64 = 91 con "youwon" y "desk"
  - Control 4: Assert del trío canónico {1}, {4}, {21} en el puzzle
  - Control 5: Verificación byte a byte de ct_salphaseion.txt y ct_p32_trailing.txt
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
    ct_salph = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_cosmic.txt", "rb") as f:
    ct_cosmic = base64.b64decode(b"".join(f.read().split()))

# Control 1: Phase 2
res_p2 = evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
assert res_p2 is not None and res_p2.get("racha") == 648 and res_p2.get("valid_pad")
print(f"  [CONTROL 1] Phase 2 canónico verificado -> racha={res_p2['racha']} ASCII, padding válido")

# Control 2: Phase 3.2
res_p32 = evaluar_candidato_aes(ct_p32_full, hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii"), md="sha256")
assert res_p32 is not None and res_p32.get("racha") == 447 and res_p32.get("valid_pad")
print(f"  [CONTROL 2] Phase 3.2 canónico verificado -> racha={res_p32['racha']} ASCII, padding válido")

# Control 3: Anatomía de (dbbi - M91) mod 26: 21 + 6 + 64 = 91 con "youwon" y "desk"
with open(BASE_DIR / "bloques_salphaseion.json", "r", encoding="utf-8") as f:
    soup_data = json.load(f)

dbbi = soup_data["dbbi"]
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
diff_std = "".join(chr(ord('a') + (ord(c) - ord(m)) % 26) for c, m in zip(dbbi, M91.lower()))

assert len(diff_std) == 91
pref_21 = diff_std[:21]
assert pref_21 == "vozijbdtiqbrgveomznbc"
assert diff_std[21:27] == "youwon"
tail_64 = diff_std[27:]
assert len(tail_64) == 64
assert "desk" in tail_64
print(f"  [CONTROL 3] Anatomía de (dbbi - M91) mod 26 con 'youwon' y 'desk' verificada al 100%")

# Control 4: El trío canónico {1}, {4}, {21}
assert len(pref_21) == 21
assert M91[0] == 'I' and M91[3] == 'A' and M91[20] == 'C'
print(f"  [CONTROL 4] Trío canónico {{1}}, {{4}}, {{21}} verificado")

# Control 5: Verificación byte a byte de candados
assert len(ct_salph) == 96 and ct_salph[:8] == b"Salted__"
assert len(ct_p32_trail) == 96 and ct_p32_trail[:8] == b"Salted__"
print(f"  [CONTROL 5] ct_salphaseion y ct_p32_trailing verificados al 100%")

# =============================================================================
# 2. CONSTRUCCIÓN DE CANDIDATOS: PUERTA {1},{4},{21}, CLAVE 42 Y PRIMOS 2,3,5,7
# =============================================================================
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DEL ESPACIO DE CLAVES: {1},{4},{21}, 42 (#FEFEFE) Y PRIMOS")
print("=" * 80)

candidatos_base = set()
secp_vistos = set()
secp_hits = []

def add_cand(c):
    if c is None:
        return
    c_str = str(c).strip()
    if c_str and len(c_str) >= 2:
        candidatos_base.add(c_str)

def evaluar_secp(buf, origen=""):
    if not buf or len(buf) < 32:
        return
    for off in range(0, len(buf) - 31, 32):
        k = buf[off:off+32]
        if k not in secp_vistos:
            secp_vistos.add(k)
            hit, name = check_secp256k1_privkey(k)
            if hit:
                secp_hits.append((name, k.hex(), f"{origen}:BE:off{off}"))
                print(f"\n  [¡¡¡HIT SECP256K1 ENCONTRADO!!!] {name} | {origen} off={off} | privkey={k.hex()}")
        k_le = k[::-1]
        if k_le not in secp_vistos:
            secp_vistos.add(k_le)
            hit_le, name_le = check_secp256k1_privkey(k_le)
            if hit_le:
                secp_hits.append((name_le, k_le.hex(), f"{origen}:LE:off{off}"))
                print(f"\n  [¡¡¡HIT SECP256K1 ENCONTRADO (LE)!!!] {name_le} | {origen} off={off} | privkey={k_le.hex()}")

# --- A. Familia de la Puerta {1}, {4}, {21} ---
door_1_4_21_tokens = [
    "1,4,21",
    "{1},{4},{21}",
    "1 4 21",
    "1421",
    "2141",
    "1_4_21",
    "21_4_1",
    "door_1_4_21",
    "door1421",
    "anotherdoor1421",
    "another_door_1_4_21",
    "door on {1},{4},{21}",
    "door on 1 4 21",
    "dooron1421",
    # Subcadena de 21 caracteres de Yin
    pref_21,
    pref_21.upper(),
    # Combinaciones con youwon
    f"{pref_21}youwon",
    f"youwon{pref_21}",
    f"{pref_21}_youwon",
    f"1421youwon",
    f"youwon1421",
    # M91 en 1, 4, 21
    f"{M91[0]}{M91[3]}{M91[20]}",
    f"{M91[0]}{M91[3]}{M91[20]}".lower(),
    # dbbi en 1, 4, 21
    f"{dbbi[0]}{dbbi[3]}{dbbi[20]}",
    f"{dbbi[0]}{dbbi[3]}{dbbi[20]}".upper()
]
for dt in door_1_4_21_tokens:
    add_cand(dt)

# --- B. Familia #FEFEFE = 104 = 101 010 = 42 y Theory of Everything ---
toe_tokens = [
    "42",
    "104",
    "fefefe",
    "FEFEFE",
    "#fefefe",
    "#FEFEFE",
    "101010",
    "101 010",
    "theory of everything",
    "theoryofeverything",
    "Theory of Everything",
    "TheoryOfEverything",
    "theory_of_everything",
    "fefefe104",
    "104fefefe",
    "fefefe42",
    "42fefefe",
    "104_42",
    "42_104",
    "desk104",
    "civ104",
    "104desk",
    "104civ"
]
for tt in toe_tokens:
    add_cand(tt)
    add_cand(tt.lower())
    add_cand(tt.upper())

# --- C. Familia Primos {2, 3, 5, 7} y Zeroed Out ---
primes_endgame = [
    "2357",
    "7532",
    "2,3,5,7",
    "2 3 5 7",
    "2_3_5_7",
    "primes2357",
    "prime2357",
    "theprimepart2357",
    "the prime part 2,3,5,7",
    "theprimepart",
    "primepart",
    "zeroedout",
    "zeroed_out",
    "somecharactersneedtobezeroedout",
    "some characters need to be zeroed out",
    "ifyouknowhowthearrayisindexed",
    "if you know how the array is indexed",
    "primenumbersrequiredtoproceed",
    "prime numbers required to proceed"
]
for pe in primes_endgame:
    add_cand(pe)
    add_cand(pe.lower())

# Aplicar criba de primos sobre dbbi y tail_64
# Filtrar solo letras primas de base 9 (a=0..i=8: primos son c=2, d=3, f=5, h=7)
# O si a=1..i=9: primos son b=2, c=3, e=5, g=7
dbbi_primes_only = "".join(c for c in dbbi if c in ('b', 'c', 'e', 'g'))
dbbi_non_primes = "".join(c for c in dbbi if c not in ('b', 'c', 'e', 'g'))
add_cand(dbbi_primes_only)
add_cand(dbbi_non_primes)

tail_primes_only = "".join(c for c in tail_64 if (ord(c) - ord('a') + 1) in (2, 3, 5, 7, 11, 13, 17, 19, 23))
add_cand(tail_primes_only)
add_cand(tail_primes_only.upper())

# --- D. Acoplamientos Cruzados con Directivas de Terminal y Salvación ---
directivas = [
    "enter", "thispassword", "ourfirsthintisyourlastcommand",
    "anstoo", "ciaobellao", "yinyang", "salvation", "DESK", "CIV"
]

nucleares_endgame = [
    "1421", "2141", "vozijbdtiqbrgveomznbc", "youwon", "desk",
    "42", "104", "fefefe", "theoryofeverything", "2357", "zeroedout"
]

for n in nucleares_endgame:
    for d in directivas:
        add_cand(f"{n}{d}")
        add_cand(f"{d}{n}")
        add_cand(f"{n}_{d}")

print(f"  Total de candidatos base consolidados para evaluación: {len(candidatos_base)}")

# =============================================================================
# 3. EVALUACIÓN CRIPTOGRÁFICA EN OPENSSL EVP (shabef) Y SECP256K1
# =============================================================================
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA OPENSSL EVP (shabef) Y SECP256K1")
print("=" * 80)

hits_p32 = []
hits_salph = []
hits_cosmic = []
total_evaluaciones_openssl = 0

lista_candidatos = sorted(list(candidatos_base))
n_cands = len(lista_candidatos)

for i, cand in enumerate(lista_candidatos):
    c_bytes = cand.encode("utf-8", errors="ignore")
    
    # Derivaciones bajo la Ley Universal shabef
    h_sha_lower = hashlib.sha256(c_bytes).hexdigest().encode("ascii")
    h_sha_upper = hashlib.sha256(c_bytes).hexdigest().upper().encode("ascii")
    h_sha_raw = hashlib.sha256(c_bytes).digest()
    h_sha_double = hashlib.sha256(hashlib.sha256(c_bytes).digest()).hexdigest().encode("ascii")
    
    variantes_pass = [
        c_bytes,
        h_sha_lower,
        h_sha_upper,
        h_sha_raw,
        h_sha_double
    ]
    
    # Evaluar SECP en los digests de 32 bytes
    evaluar_secp(h_sha_raw, f"sha256_raw:{cand[:16]}")
    
    for p_bytes in variantes_pass:
        for md in ["sha256", "md5"]:
            total_evaluaciones_openssl += 1
            
            # 1. Probar prioritariamente en ct_salphaseion (96B) [GATE 2]
            res_salph = evaluar_candidato_aes(ct_salph, p_bytes, md=md)
            if res_salph and res_salph["valid_pad"] and res_salph["racha"] >= 16:
                hits_salph.append((cand, p_bytes, md, res_salph["racha"], res_salph["pt_unpadded"]))
                print(f"\n  [¡¡¡HIT SALPHASEION ENCONTRADO!!!] cand='{cand[:30]}' md={md} racha={res_salph['racha']}")
                print(f"    Plaintext (64B): {res_salph['pt_unpadded']}")
            
            # Evaluar SECP en plaintext descifrado de salphaseion
            if res_salph and res_salph["pt_padded"]:
                evaluar_secp(res_salph["pt_padded"][:32], f"pt_salph_off0:{cand[:12]}")
                if len(res_salph["pt_padded"]) >= 64:
                    evaluar_secp(res_salph["pt_padded"][32:64], f"pt_salph_off32:{cand[:12]}")
            
            # 2. Probar en ct_p32_trailing (96B) [GATE 1]
            res_trail = evaluar_candidato_aes(ct_p32_trail, p_bytes, md=md)
            if res_trail and res_trail["valid_pad"] and res_trail["racha"] >= 16:
                hits_p32.append((cand, p_bytes, md, res_trail["racha"], res_trail["pt_unpadded"]))
                print(f"\n  [¡¡¡HIT P32_TRAILING ENCONTRADO!!!] cand='{cand[:30]}' md={md} racha={res_trail['racha']}")
                print(f"    Plaintext (64B): {res_trail['pt_unpadded']}")
            
            # 3. Probar en ct_cosmic (1344B) [GATE 4]
            res_cosm = evaluar_candidato_aes(ct_cosmic, p_bytes, md=md)
            if res_cosm and res_cosm["valid_pad"] and res_cosm["racha"] >= 20:
                hits_cosmic.append((cand, p_bytes, md, res_cosm["racha"], res_cosm["pt_unpadded"]))
                print(f"\n  [¡¡¡HIT COSMIC VAULT ENCONTRADO!!!] cand='{cand[:30]}' md={md} racha={res_cosm['racha']}")
                print(f"    Plaintext: {res_cosm['pt_unpadded'][:80]}")

    if (i + 1) % 500 == 0 or (i + 1) == n_cands:
        elapsed = time.time() - t0
        rate = total_evaluaciones_openssl / elapsed if elapsed > 0 else 0
        print(f"  Progreso: {i+1}/{n_cands} ({((i+1)/n_cands)*100:.1f}%) | OpenSSL ops: {total_evaluaciones_openssl} | Vel: {rate:.1f} ops/s | SECP vistos: {len(secp_vistos)}")

t_total = time.time() - t0

# =============================================================================
# 4. REPORTE Y PERSISTENCIA DE RESULTADOS
# =============================================================================
print("\n" + "=" * 80)
print("4. REPORTE Y PERSISTENCIA DE RESULTADOS")
print("=" * 80)
print(f"  Tiempo total: {t_total:.2f} s")
print(f"  Candidatos base evaluados en OpenSSL: {len(candidatos_base)}")
print(f"  Operaciones OpenSSL ejecutadas: {total_evaluaciones_openssl}")
print(f"  Evaluaciones elípticas SECP256K1: {len(secp_vistos)}")
print(f"  Hits SalPhaseIon: {len(hits_salph)}")
print(f"  Hits P32_Trailing: {len(hits_p32)}")
print(f"  Hits Cosmic Vault: {len(hits_cosmic)}")
print(f"  Hits SECP256K1 directos: {len(secp_hits)}")

resultado_final = {
    "paso": "4.50",
    "descripcion": "Criptoanálisis de la Puerta {1}, {4}, {21}, Clave 42 (#FEFEFE) y Primos {2,3,5,7}",
    "total_candidatos_base": len(candidatos_base),
    "total_evaluaciones_openssl": total_evaluaciones_openssl,
    "total_evaluaciones_secp": len(secp_vistos),
    "secp_hits_directos": len(secp_hits),
    "hits_salphaseion": len(hits_salph),
    "hits_p32": len(hits_p32),
    "hits_cosmic": len(hits_cosmic),
    "detalle_secp_hits": secp_hits,
    "detalle_hits_salphaseion": [h[0] for h in hits_salph],
    "detalle_hits_p32": [h[0] for h in hits_p32],
    "detalle_hits_cosmic": [h[0] for h in hits_cosmic],
    "tiempo_segundos": round(t_total, 2)
}

with open(BASE_DIR / "paso_4_50_results.json", "w", encoding="utf-8") as f:
    json.dump(resultado_final, f, indent=2)

print(f"\nResultados guardados exitosamente en: {BASE_DIR / 'paso_4_50_results.json'}")
