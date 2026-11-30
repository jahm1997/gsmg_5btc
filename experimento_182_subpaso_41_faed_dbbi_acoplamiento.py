#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 182: Sub-Paso 4.1 — Acoplamiento Modular 570 = 6 * 91 + 24
Operación de los 6 Bloques de faed (570 chars) sobre dbbi (91 chars) y Aislamiento del Residuo de 24.

Objetivo:
Investigar matemáticamente la relación exacta 570 = 6 * 91 + 24 en la sopa de SalPhaseIon:
1. faed (570 chars) se compone exactamente de 6 bloques de 91 chars (la longitud de dbbi) y un residuo de 24 chars (pi(91) = 24).
2. Operaciones de los 6 bloques sobre dbbi:
   - Aritmética modular mod 9 (ya que dbbi y faed usan estrictamente el alfabeto 'a'..'i'):
     * Suma acumulada de los 6 bloques: S_j = sum(B_k[j]) mod 9
     * dbbi + S mod 9, dbbi - S mod 9, S - dbbi mod 9
     * Bloque por bloque: (dbbi + B_k) mod 9 y (dbbi - B_k) mod 9 para k=0..5
   - Operaciones criptográficas mod 26 (Vigenère / Beaufort / Autoclave) mapeando a 'a'..'z'.
3. Aislamiento e interacción del residuo de 24 caracteres:
   - tail24: faed[546:570] ("ibibbibdcbahaidhfahiihic")
   - head24: faed[0:24] ("faedggeedfcbdabhhggcadcf")
   - Interacción con las 24 posiciones primas de dbbi:
     * tail24 +/- dbbi_primes mod 9 y mod 26
     * Partición por las 9 celdas amarillas y 15 celdas azules
4. Ensambles con la Receta Cósmica canónica y la estructura shabef:
   - [residuo / combinación] + [matrixsumlist] + [ciaobellao]
   - Cruces con thispassword y shabef
5. Oráculo multicapa sobre salph_inner (80B), ct_cosmic (1328B) y ct_p32_trailing (80B).
6. Control positivo plantado verificado.
"""

import os
import sys
import base64
import hashlib
import ecdsa
import base58
from Crypto.Cipher import AES

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
SOPA_FILE = os.path.join(BASE_DIR, "sopa_salphaseion_cruda.txt")
SALPH_FILE = os.path.join(BASE_DIR, "ct_salphaseion.txt")
COSMIC_FILE = os.path.join(BASE_DIR, "ct_cosmic.txt")
P32_FILE = os.path.join(BASE_DIR, "ct_p32_trailing.txt")

TARGET_GSMG = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
TARGET_LUCY = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"
SECP256K1_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141

def load_oracle(path):
    with open(path, "r", encoding="utf-8") as f:
        raw = base64.b64decode(f.read().strip())
    assert raw[:8] == b"Salted__"
    return raw[8:16], raw[16:]

SALPH_SALT, SALPH_CT = load_oracle(SALPH_FILE)
COSMIC_SALT, COSMIC_CT = load_oracle(COSMIC_FILE)
P32_SALT, P32_CT = load_oracle(P32_FILE)

print("[*] Oráculos cargados:")
print(f"    salph_inner: salt={SALPH_SALT.hex()}, ct={len(SALPH_CT)}B")
print(f"    ct_cosmic  : salt={COSMIC_SALT.hex()}, ct={len(COSMIC_CT)}B")
print(f"    p32_trail  : salt={P32_SALT.hex()}, ct={len(P32_CT)}B")

# Cargar sopa
with open(SOPA_FILE, "r", encoding="utf-8") as f:
    sopa_raw = f.read().strip()

c0 = sopa_raw.split('z')[0]
assert len(c0) == 765
dbbi = c0[:91]
abba1 = c0[91:91+104]
faed = c0[91+104:]
assert len(dbbi) == 91
assert len(faed) == 570

print(f"[*] Textos cargados de la Sopa:")
print(f"    dbbi (91) : {dbbi[:20]}...{dbbi[-10:]}")
print(f"    faed (570): {faed[:20]}...{faed[-10:]}")

def privkey_to_address(k_bytes, compressed=True):
    try:
        sk = ecdsa.SigningKey.from_string(k_bytes, curve=ecdsa.SECP256k1)
        vk = sk.verifying_key
        if compressed:
            pub = (b'\x02' if vk.pubkey.point.y() % 2 == 0 else b'\x03') + vk.pubkey.point.x().to_bytes(32, 'big')
        else:
            pub = b'\x04' + vk.to_string()
        h160 = hashlib.new('ripemd160', hashlib.sha256(pub).digest()).digest()
        return base58.b58encode_check(b'\x00' + h160).decode()
    except Exception:
        return None

def evaluate_plaintext(pt, target_name, source_info):
    # Claves SECP256k1 de 32B
    if len(pt) == 32:
        k_int = int.from_bytes(pt, 'big')
        if 0 < k_int < SECP256K1_N:
            addr_c = privkey_to_address(pt, True)
            addr_u = privkey_to_address(pt, False)
            if addr_c in (TARGET_GSMG, TARGET_LUCY) or addr_u in (TARGET_GSMG, TARGET_LUCY):
                print(f"\n[!!!] VICTORIA DIRECTA: Clave privada encontrada en {target_name} -> {addr_c} / {addr_u}")
                print(f"      k = {pt.hex()}")
                print(f"      Info: {source_info}\n")
                return True
    elif len(pt) == 64:
        k1 = pt[:32]
        k2 = pt[32:]
        k1_int = int.from_bytes(k1, 'big')
        k2_int = int.from_bytes(k2, 'big')
        if 0 < k1_int < SECP256K1_N and 0 < k2_int < SECP256K1_N:
            addr1_c = privkey_to_address(k1, True)
            addr2_c = privkey_to_address(k2, True)
            if addr1_c in (TARGET_GSMG, TARGET_LUCY) or addr2_c in (TARGET_GSMG, TARGET_LUCY):
                print(f"\n[!!!] VICTORIA TOTAL (2 CLAVES): Encontradas en {target_name}!")
                print(f"      k1 = {k1.hex()} -> {addr1_c}")
                print(f"      k2 = {k2.hex()} -> {addr2_c}")
                print(f"      Info: {source_info}\n")
                return True

    # WIF
    for prefix in (b"5", b"K", b"L"):
        if pt.startswith(prefix):
            try:
                base58.b58decode_check(pt)
                print(f"\n[!] ¡HIT WIF en {target_name}!: {pt} (Info: {source_info})")
                return True
            except Exception:
                pass

    # Texto legible
    printable_chars = set(range(32, 127)) | {9, 10, 13}
    longest_run = 0
    current_run = 0
    printable_count = 0
    for b in pt:
        if b in printable_chars:
            printable_count += 1
            current_run += 1
            if current_run > longest_run: longest_run = current_run
        else:
            current_run = 0
            
    ratio = printable_count / max(1, len(pt))
    if ratio >= 0.65 or longest_run >= 24:
        print(f"\n[!] ¡HIT Texto en {target_name}!: Ratio {ratio:.2f}, Racha {longest_run}")
        print(f"    Plaintext: {pt[:100]}...")
        print(f"    Info: {source_info}")
        return True

    return False

def evp_bytestokey(pw_bytes, salt, md="sha256", key_len=32, iv_len=16):
    d = b""
    d_i = b""
    dg = hashlib.sha256 if md == "sha256" else hashlib.md5
    while len(d) < (key_len + iv_len):
        d_i = dg(d_i + pw_bytes + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

# Partición de faed en 6 bloques de 91 y residuo de 24
blocks_tail = [faed[i*91:(i+1)*91] for i in range(6)]
tail24 = faed[546:570]
head24 = faed[:24]
blocks_head = [faed[24+i*91:24+(i+1)*91] for i in range(6)]

primes_24 = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89]
yellow_indices_in_24 = [4, 8, 9, 14, 17, 18, 20, 21, 23] # 0-based index among the 24 primes
blue_indices_in_24 = [0, 1, 2, 3, 5, 6, 7, 10, 11, 12, 13, 15, 16, 19, 22]

dbbi_primes_1b = "".join(dbbi[p-1] for p in primes_24)

# Funciones de mapeo
def c_to_v9(c): return ord(c) - ord('a') # 0..8
def v9_to_c(v): return chr(ord('a') + (v % 9))
def c_to_v26(c): return ord(c) - ord('a') # 0..25
def v26_to_c(v): return chr(ord('a') + (v % 26))

candidatos_base = set()

# 1. Los residuos de 24 caracteres directos
candidatos_base.add(tail24)
candidatos_base.add(head24)
candidatos_base.add(dbbi_primes_1b)

# 2. Operaciones entre el residuo de 24 y dbbi_primes
for res24 in [tail24, head24]:
    # Mod 9
    sum_mod9 = "".join(v9_to_c(c_to_v9(r) + c_to_v9(d)) for r, d in zip(res24, dbbi_primes_1b))
    diff_mod9_1 = "".join(v9_to_c(c_to_v9(r) - c_to_v9(d)) for r, d in zip(res24, dbbi_primes_1b))
    diff_mod9_2 = "".join(v9_to_c(c_to_v9(d) - c_to_v9(r)) for r, d in zip(res24, dbbi_primes_1b))
    candidatos_base.add(sum_mod9)
    candidatos_base.add(diff_mod9_1)
    candidatos_base.add(diff_mod9_2)
    
    # Mod 26 (Vigenère / Beaufort)
    sum_mod26 = "".join(v26_to_c(c_to_v26(r) + c_to_v26(d)) for r, d in zip(res24, dbbi_primes_1b))
    diff_mod26_1 = "".join(v26_to_c(c_to_v26(r) - c_to_v26(d)) for r, d in zip(res24, dbbi_primes_1b))
    diff_mod26_2 = "".join(v26_to_c(c_to_v26(d) - c_to_v26(r)) for r, d in zip(res24, dbbi_primes_1b))
    candidatos_base.add(sum_mod26)
    candidatos_base.add(diff_mod26_1)
    candidatos_base.add(diff_mod26_2)
    
    # Partición en 9 amarillas y 15 azules
    y_part = "".join(res24[i] for i in yellow_indices_in_24)
    b_part = "".join(res24[i] for i in blue_indices_in_24)
    candidatos_base.add(y_part)
    candidatos_base.add(b_part)
    candidatos_base.add(y_part + b_part)
    candidatos_base.add(b_part + y_part)

# 3. Operaciones de los 6 bloques sobre dbbi (longitud 91)
for blocks, label in [(blocks_tail, "tail_blocks"), (blocks_head, "head_blocks")]:
    # Suma acumulada de los 6 bloques
    sum_all_v9 = [0]*91
    sum_all_v26 = [0]*91
    for b in blocks:
        for j in range(91):
            sum_all_v9[j] += c_to_v9(b[j])
            sum_all_v26[j] += c_to_v26(b[j])
            
    # Interacción con dbbi
    dbbi_plus_sum_m9 = "".join(v9_to_c(c_to_v9(dbbi[j]) + sum_all_v9[j]) for j in range(91))
    dbbi_minus_sum_m9 = "".join(v9_to_c(c_to_v9(dbbi[j]) - sum_all_v9[j]) for j in range(91))
    sum_minus_dbbi_m9 = "".join(v9_to_c(sum_all_v9[j] - c_to_v9(dbbi[j])) for j in range(91))
    
    dbbi_plus_sum_m26 = "".join(v26_to_c(c_to_v26(dbbi[j]) + sum_all_v26[j]) for j in range(91))
    dbbi_minus_sum_m26 = "".join(v26_to_c(c_to_v26(dbbi[j]) - sum_all_v26[j]) for j in range(91))
    
    candidatos_base.add(dbbi_plus_sum_m9)
    candidatos_base.add(dbbi_minus_sum_m9)
    candidatos_base.add(sum_minus_dbbi_m9)
    candidatos_base.add(dbbi_plus_sum_m26)
    candidatos_base.add(dbbi_minus_sum_m26)
    
    # Extraer los 24 primos de estos resultados de 91 chars
    for res91 in [dbbi_plus_sum_m9, dbbi_minus_sum_m9, sum_minus_dbbi_m9, dbbi_plus_sum_m26, dbbi_minus_sum_m26]:
        r24 = "".join(res91[p-1] for p in primes_24)
        candidatos_base.add(r24)

    # Cada bloque individual actuando sobre dbbi
    for k, b in enumerate(blocks):
        bk_sum_m9 = "".join(v9_to_c(c_to_v9(dbbi[j]) + c_to_v9(b[j])) for j in range(91))
        bk_diff_m9 = "".join(v9_to_c(c_to_v9(dbbi[j]) - c_to_v9(b[j])) for j in range(91))
        bk_sum_m26 = "".join(v26_to_c(c_to_v26(dbbi[j]) + c_to_v26(b[j])) for j in range(91))
        bk_diff_m26 = "".join(v26_to_c(c_to_v26(dbbi[j]) - c_to_v26(b[j])) for j in range(91))
        
        candidatos_base.add(bk_sum_m9)
        candidatos_base.add(bk_diff_m9)
        candidatos_base.add(bk_sum_m26)
        candidatos_base.add(bk_diff_m26)
        
        # 24 primos de cada uno
        candidatos_base.add("".join(bk_sum_m9[p-1] for p in primes_24))
        candidatos_base.add("".join(bk_diff_m9[p-1] for p in primes_24))
        candidatos_base.add("".join(bk_sum_m26[p-1] for p in primes_24))
        candidatos_base.add("".join(bk_diff_m26[p-1] for p in primes_24))

# 4. Ensambles con la Receta Cósmica (3 ingredientes)
matrixsumlist = "6108766549978798108108736759668"
ciaobellao = "ciaobellao"

core_candidates = [
    tail24, head24,
    "".join(v9_to_c(c_to_v9(r) + c_to_v9(d)) for r, d in zip(tail24, dbbi_primes_1b)),
    "".join(v9_to_c(c_to_v9(r) - c_to_v9(d)) for r, d in zip(tail24, dbbi_primes_1b)),
    "".join(v26_to_c(c_to_v26(r) + c_to_v26(d)) for r, d in zip(tail24, dbbi_primes_1b)),
    "".join(v26_to_c(c_to_v26(r) - c_to_v26(d)) for r, d in zip(tail24, dbbi_primes_1b))
]

for item in core_candidates:
    for sep in ["", " ", "-", "\n"]:
        receta = f"{item}{sep}{matrixsumlist}{sep}{ciaobellao}"
        candidatos_base.add(receta)
        candidatos_base.add(hashlib.sha256(receta.encode('utf-8')).hexdigest())
        receta_inv = f"{matrixsumlist}{sep}{item}{sep}{ciaobellao}"
        candidatos_base.add(receta_inv)

# 5. Cruces con salph_inner (thispassword y shabef)
for item in core_candidates:
    candidatos_base.add(f"thispassword{item}")
    candidatos_base.add(f"{item}thispassword")
    candidatos_base.add(f"shabef{item}")
    candidatos_base.add(f"{item}shabef")

print(f"[*] Total candidatos base generados en Sub-Paso 4.1: {len(candidatos_base)}")

# Multiplicación D2 (4 modos)
candidatos_transformados = []
for cand in candidatos_base:
    b_cand = cand.encode('utf-8', errors='ignore')
    h1 = hashlib.sha256(b_cand).hexdigest()
    d1 = hashlib.sha256(b_cand).digest()
    h2 = hashlib.sha256(h1.encode('utf-8')).hexdigest()
    
    candidatos_transformados.append((b_cand, f"raw: {cand[:25]}"))
    candidatos_transformados.append((h1.encode('utf-8'), f"hex(sha256): {cand[:25]}"))
    candidatos_transformados.append((d1, f"bin(sha256): {cand[:25]}"))
    candidatos_transformados.append((h2.encode('utf-8'), f"double_hex: {cand[:25]}"))

# Control positivo plantado
ctrl_pw = b"CONTROL_POSITIVO_P41_ACOPLAMIENTO_FAED_DBBI"
ctrl_salt = b"CTRLSALT"
ctrl_key, ctrl_iv = evp_bytestokey(ctrl_pw, ctrl_salt, "sha256")
ctrl_cipher = AES.new(ctrl_key, AES.MODE_CBC, ctrl_iv)
ctrl_pt = b"GSMG_VALID_PLAINTEXT_TEST_ORACLE_CALIBRATION_OK_SUBPASO41"
pad_len = 16 - (len(ctrl_pt) % 16)
ctrl_ct = ctrl_cipher.encrypt(ctrl_pt + bytes([pad_len]*pad_len))

candidatos_transformados.append((ctrl_pw, "CONTROL_POSITIVO"))

print(f"[*] Total candidatos transformados listos para descifrado: {len(candidatos_transformados)}")

oraculos = [
    ("salph_inner", SALPH_SALT, SALPH_CT),
    ("ct_cosmic", COSMIC_SALT, COSMIC_CT),
    ("ct_p32_trailing", P32_SALT, P32_CT)
]

total_ops = 0
hits_totales = 0
valid_paddings = 0

print("\n[*] Iniciando Descifrado AES-256-CBC Multicapa...")

for pw_bytes, info in candidatos_transformados:
    is_ctrl = (pw_bytes == ctrl_pw)
    
    # 1. Probar control positivo
    if is_ctrl:
        key, iv = evp_bytestokey(ctrl_pw, ctrl_salt, "sha256")
        cipher = AES.new(key, AES.MODE_CBC, iv)
        pt = cipher.decrypt(ctrl_ct)
        pad = pt[-1]
        if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]*pad):
            unpad = pt[:-pad]
            if evaluate_plaintext(unpad, "CONTROL_POSITIVO", "Verificación del Oráculo"):
                print("[+] Control Positivo PLANTADO: ¡VERIFICADO EXITOSAMENTE!")
        continue

    # 2. Evaluar contra los 3 candados
    for orac_name, salt, ct in oraculos:
        # A. OpenSSL EVP con SHA-256
        key, iv = evp_bytestokey(pw_bytes, salt, md="sha256")
        cipher = AES.new(key, AES.MODE_CBC, iv)
        pt = cipher.decrypt(ct)
        total_ops += 1
        pad = pt[-1]
        if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]*pad):
            valid_paddings += 1
            if evaluate_plaintext(pt[:-pad], orac_name, f"EVP-SHA256 {info}"):
                hits_totales += 1

        # B. OpenSSL EVP con MD5
        key, iv = evp_bytestokey(pw_bytes, salt, md="md5")
        cipher = AES.new(key, AES.MODE_CBC, iv)
        pt = cipher.decrypt(ct)
        total_ops += 1
        pad = pt[-1]
        if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]*pad):
            valid_paddings += 1
            if evaluate_plaintext(pt[:-pad], orac_name, f"EVP-MD5 {info}"):
                hits_totales += 1

        # C. RAW AES (si pw_bytes es de 32 bytes)
        if len(pw_bytes) == 32:
            cipher = AES.new(pw_bytes, AES.MODE_CBC, salt + salt)
            pt = cipher.decrypt(ct)
            total_ops += 1
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]*pad):
                valid_paddings += 1
                if evaluate_plaintext(pt[:-pad], orac_name, f"RAW-AES-saltIV {info}"):
                    hits_totales += 1

print(f"\n[+] Experimento 182 (Sub-Paso 4.1) completado:")
print(f"    - Operaciones AES ejecutadas: {total_ops}")
print(f"    - Paddings PKCS#7 válidos encontrados: {valid_paddings}")
print(f"    - Hits reales detectados: {hits_totales}")

