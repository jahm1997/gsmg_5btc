# -*- coding: utf-8 -*-
"""
Paso 4.49: Criptoanálisis de BigInt / Base 10 -> Hex sobre dbbi (91 Caracteres):
La Ley de la Frontera de Bytes (39 Bytes), la Inserción de Ceros en las Tres Unidades [17, 45, 89],
y la Extracción de la Clave Binaria de Salvación (yellowblueprimes)
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (96B OpenSSL AES-256-CBC, salt 3ab585348552415d) [DIANA PRINCIPAL: GATE 2]
  - ct_p32_trailing.txt (96B OpenSSL AES-256-CBC, salt b45a5e3d827593ca) [GATE 1]
  - ct_cosmic.txt (1344B OpenSSL AES-256-CBC, salt 2d3f6fe06dc950e6) [GATE 4]
Controles positivos obligatorios:
  - Control 1: Phase 2 ("causality" -> SHA-256) -> racha=648 ASCII, valid_pad=True
  - Control 2: Phase 3.2 ("jacquefresco..." -> SHA-256) -> racha=447 ASCII, valid_pad=True
  - Control 3: Decodificación exacta de cfob (29 chars) -> BigInt -> Hex -> ASCII: b"thispassword"
  - Control 4: Decodificación exacta de agda (63 chars) -> BigInt -> Hex -> ASCII: b"lastwordsbeforearchichoice"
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

# Control 3: Decodificación exacta de cfob -> "thispassword"
s_cfob = "cfobfdhgdobdgooiigdocdaoofidh"
digits_map_cfob = {c: str(ord(c) - ord('a') + 1) for c in 'abcdefghi'}
digits_map_cfob['o'] = '0'
dec_cfob = "".join(digits_map_cfob[c] for c in s_cfob)
h_cfob = hex(int(dec_cfob))[2:]
if len(h_cfob) % 2 != 0: h_cfob = '0' + h_cfob
pt_cfob = bytes.fromhex(h_cfob)
assert pt_cfob == b"thispassword"
print(f"  [CONTROL 3] Decodificación canónica de cfob a b'thispassword' verificada al 100%")

# Control 4: Decodificación exacta de agda -> "lastwordsbeforearchichoice"
s_agda = "agdafaoaheiecggchgicbbhcgbehcfcoabicfdhhcdbbcagbdaiobbgbeadedde"
dec_agda = "".join(digits_map_cfob[c] for c in s_agda)
h_agda = hex(int(dec_agda))[2:]
if len(h_agda) % 2 != 0: h_agda = '0' + h_agda
pt_agda = bytes.fromhex(h_agda)
assert pt_agda == b"lastwordsbeforearchichoice"
print(f"  [CONTROL 4] Decodificación canónica de agda a b'lastwordsbeforearchichoice' verificada al 100%")

# Control 5: Verificación byte a byte de candados
assert len(ct_p32_trail) == 96 and ct_p32_trail[:8] == b"Salted__"
assert len(ct_salph) == 96 and ct_salph[:8] == b"Salted__"
assert ct_p32_trail[8:16].hex() == "b45a5e3d827593ca"
assert ct_salph[8:16].hex() == "3ab585348552415d"
print(f"  [CONTROL 5] ct_salphaseion y ct_p32_trailing verificados al 100%")

# =============================================================================
# 2. CONSTRUCCIÓN DE CANDIDATOS: BIGINT DE DBBI Y LEY DE LA FRONTERA DE BYTES
# =============================================================================
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DEL ESPACIO DE CLAVES: BIGINT DE DBBI Y 39 BYTES")
print("=" * 80)

with open(BASE_DIR / "bloques_salphaseion.json", "r", encoding="utf-8") as f:
    soup_data = json.load(f)

dbbi = soup_data["dbbi"]
assert len(dbbi) == 91

# Verificar la anatomía de las 3 unidades 'a'
indices_a = [i for i, c in enumerate(dbbi) if c == 'a']
assert indices_a == [16, 44, 88]  # 0-based
assert [i+1 for i in indices_a] == [17, 45, 89]  # 1-based

candidatos_base = set()
secp_vistos = set()
secp_hits = []

def add_cand(c):
    if c is None:
        return
    if isinstance(c, bytes):
        try:
            c_str = c.decode("latin-1")
            candidatos_base.add(c_str)
        except Exception:
            pass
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

# Función auxiliar para convertir cadena decimal a bytes
def dec_to_bytes(dec_str):
    if not dec_str:
        return b""
    val = int(dec_str)
    h = hex(val)[2:]
    if len(h) % 2 != 0:
        h = '0' + h
    return bytes.fromhex(h)

def procesar_buffer_bytes(b_buf, label):
    if not b_buf:
        return
    # Buffer completo como hex string
    h_hex = b_buf.hex()
    add_cand(h_hex)
    add_cand(h_hex.upper())
    
    # Bytes directos como ISO-8859-1 string
    add_cand(b_buf.decode("latin-1", errors="ignore"))
    
    # Evaluar SECP en los 32-byte buffers
    evaluar_secp(b_buf, label)
    
    # Ventanas deslizantes de 32 bytes (para claves privadas directas y passwords de 32B)
    if len(b_buf) >= 32:
        for off in range(len(b_buf) - 31):
            w32 = b_buf[off:off+32]
            evaluar_secp(w32, f"{label}:w32_off{off}")
            add_cand(w32.hex())
            add_cand(w32.hex().upper())
            add_cand(w32.decode("latin-1", errors="ignore"))
            # Hashes SHA-256 de la ventana de 32 bytes
            add_cand(hashlib.sha256(w32).hexdigest())

# --- 1. Mapeo Decimal Canónico a..i -> 1..9 con y sin Ceros ---
# Variantes de tratamiento de las 3 unidades 'a' [16, 44, 88]
dmap = {c: str(ord(c) - ord('a') + 1) for c in 'abcdefghi'}

# Variante A: Raw 91 dígitos (sin ceros) -> 38 bytes
dec_raw = "".join(dmap[c] for c in dbbi)
b_raw = dec_to_bytes(dec_raw)
procesar_buffer_bytes(b_raw, "b_raw_91")

# Variante B: a -> '10' (inserción de 0 después de 1) -> 94 dígitos -> 39 bytes exactos
dec_10 = "".join('10' if c == 'a' else dmap[c] for c in dbbi)
b_10 = dec_to_bytes(dec_10)
procesar_buffer_bytes(b_10, "b_10_39B")

# Variante C: a -> '01' (inserción de 0 antes de 1) -> 94 dígitos -> 39 bytes exactos
dec_01 = "".join('01' if c == 'a' else dmap[c] for c in dbbi)
b_01 = dec_to_bytes(dec_01)
procesar_buffer_bytes(b_01, "b_01_39B")

# Variante D: a -> '0' (reemplazo de 'a' por 0) -> 91 dígitos -> 38 bytes
dec_a0 = "".join('0' if c == 'a' else dmap[c] for c in dbbi)
b_a0 = dec_to_bytes(dec_a0)
procesar_buffer_bytes(b_a0, "b_a0_38B")

# Variante E: Las 8 combinaciones binarias de inserción (1 vs 10) en los 3 unos
for combo in itertools.product(['1', '10'], repeat=3):
    chars_list = []
    a_idx = 0
    for c in dbbi:
        if c == 'a':
            chars_list.append(combo[a_idx])
            a_idx += 1
        else:
            chars_list.append(dmap[c])
    dec_combo = "".join(chars_list)
    b_combo = dec_to_bytes(dec_combo)
    procesar_buffer_bytes(b_combo, f"b_combo_{''.join(combo)}")

# --- 2. Cero como Sustituto de Cada Letra Individual b..i ---
for zero_char in 'bcdefghi':
    dmap_z = dict(dmap)
    dmap_z[zero_char] = '0'
    dec_z = "".join(dmap_z[c] for c in dbbi)
    b_z = dec_to_bytes(dec_z)
    procesar_buffer_bytes(b_z, f"b_zero_{zero_char}")

# --- 3. Base 9 Puro (a=0..i=8) ---
val_b9 = 0
for c in dbbi:
    val_b9 = val_b9 * 9 + (ord(c) - ord('a'))
h_b9 = hex(val_b9)[2:]
if len(h_b9) % 2 != 0: h_b9 = '0' + h_b9
b_b9 = bytes.fromhex(h_b9)
procesar_buffer_bytes(b_b9, "b_base9_36B")

# --- 4. Inserción de Ceros en Posiciones Primas (1-based) de dbbi ---
def is_prime(n):
    if n < 2: return False
    for d in range(2, int(n**0.5) + 1):
        if n % d == 0: return False
    return True

# Reemplazo de posiciones primas por 0
dec_prime_zero = "".join('0' if is_prime(i+1) else dmap[c] for i, c in enumerate(dbbi))
b_pz = dec_to_bytes(dec_prime_zero)
procesar_buffer_bytes(b_pz, "b_prime_zeroed")

# Inserción de 0 después de cada posición prima
chars_p_ins = []
for i, c in enumerate(dbbi):
    chars_p_ins.append(dmap[c])
    if is_prime(i+1):
        chars_p_ins.append('0')
dec_p_ins = "".join(chars_p_ins)
b_pi = dec_to_bytes(dec_p_ins)
procesar_buffer_bytes(b_pi, "b_prime_inserted")

# --- 5. Modulación Cruzada de las Claves de dbbi con Directivas de Terminal ---
directivas = [
    "enter", "thispassword", "ourfirsthintisyourlastcommand",
    "anstoo", "ciaobellao", "yinyang", "salvation"
]

candidatos_clave_dbbi = [
    b_10.hex(), b_01.hex(), b_raw.hex(), b_b9.hex(),
    b_10[:32].hex(), b_10[-32:].hex(),
    b_01[:32].hex(), b_01[-32:].hex(),
    b_raw[:32].hex(), b_raw[-32:].hex(),
    b_b9[:32].hex(), b_b9[-32:].hex(),
    # Versiones decimales
    dec_10, dec_01, dec_raw, str(val_b9)
]

for ck in candidatos_clave_dbbi:
    add_cand(ck)
    add_cand(ck.upper())
    for d in directivas:
        add_cand(f"{ck}{d}")
        add_cand(f"{d}{ck}")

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
    "paso": "4.49",
    "descripcion": "Criptoanálisis de BigInt / Base 10 -> Hex sobre dbbi y Ley de la Frontera de Bytes",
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

with open(BASE_DIR / "paso_4_49_results.json", "w", encoding="utf-8") as f:
    json.dump(resultado_final, f, indent=2)

print(f"\nResultados guardados exitosamente en: {BASE_DIR / 'paso_4_49_results.json'}")
