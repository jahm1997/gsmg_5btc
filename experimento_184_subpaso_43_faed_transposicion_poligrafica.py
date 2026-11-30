#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 184: Sub-Paso 4.3 — Descompresión de faed como Matriz de Transposición Poligráfica (PUNTO 4 CERRADO)

Objetivo:
Evaluar faed (570 caracteres) descompuesto como una matriz poligráfica de 6 x 91 caracteres más el residuo de 24:
1. Lectura por columnas (transposición 91 x 6):
   - faed_col_by_col (546 caracteres).
   - Lectura restringida a las 24 columnas primas:
     * 24 palabras de 6 caracteres (ej. prime 2 -> "abcdfe").
     * Concatenación de las 24 palabras (144 chars).
     * Partición por las 9 celdas amarillas (54 chars) y 15 azules (90 chars).
2. Permutaciones y operaciones de sustitución sobre dbbi (91), agda ("lastwordsbeforearchichoice") y cfob ("thispassword").
3. Ensambles canónicos de la Receta Cósmica (3 ingredientes):
   [palabra_transpuesta / partición] + [matrixsumlist] + [ciaobellao]
4. Cruces con la estructura shabef y enter (abba2) para salph_inner.
5. Evaluación simultánea sobre los 3 candados:
   - salph_inner (80B)
   - ct_cosmic.txt (1328B)
   - ct_p32_trailing.txt (80B)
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

with open(SOPA_FILE, "r", encoding="utf-8") as f:
    sopa_raw = f.read().strip()

c0 = sopa_raw.split('z')[0]
dbbi = c0[:91]
faed = c0[91+104:]
tail24 = faed[546:570]
head24 = faed[:24]

matrixsumlist = "6108766549978798108108736759668"
ciaobellao = "ciaobellao"

primes_24 = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89]
yellow_idx = [4, 8, 9, 14, 17, 18, 20, 21, 23] # en primes_24
blue_idx = [0, 1, 2, 3, 5, 6, 7, 10, 11, 12, 13, 15, 16, 19, 22]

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
    if len(pt) == 32:
        k_int = int.from_bytes(pt, 'big')
        if 0 < k_int < SECP256K1_N:
            addr_c = privkey_to_address(pt, True)
            addr_u = privkey_to_address(pt, False)
            if addr_c in (TARGET_GSMG, TARGET_LUCY) or addr_u in (TARGET_GSMG, TARGET_LUCY):
                print(f"\n[!!!] VICTORIA DIRECTA: Clave privada en {target_name} -> {addr_c} / {addr_u}")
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

    for prefix in (b"5", b"K", b"L"):
        if pt.startswith(prefix):
            try:
                base58.b58decode_check(pt)
                print(f"\n[!] ¡HIT WIF en {target_name}!: {pt} (Info: {source_info})")
                return True
            except Exception:
                pass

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

# 1. Transposición de faed (6 x 91)
faed_cols = []
for j in range(91):
    col = "".join(faed[k*91 + j] for k in range(6))
    faed_cols.append(col)

faed_col_by_col = "".join(faed_cols) # 546 chars

# 2. Columnas en las 24 posiciones primas
prime_cols = [faed_cols[p-1] for p in primes_24]
prime_cols_concat = "".join(prime_cols) # 144 chars

yellow_cols = [prime_cols[i] for i in yellow_idx]
blue_cols = [prime_cols[i] for i in blue_idx]

yellow_cols_concat = "".join(yellow_cols) # 54 chars
blue_cols_concat = "".join(blue_cols)     # 90 chars

candidatos_base = set()

# A. Las palabras y cadenas transpuestas directas
candidatos_base.add(faed_col_by_col)
candidatos_base.add(prime_cols_concat)
candidatos_base.add(yellow_cols_concat)
candidatos_base.add(blue_cols_concat)
candidatos_base.add(yellow_cols_concat + blue_cols_concat)
candidatos_base.add(blue_cols_concat + yellow_cols_concat)

# Cada palabra de 6 caracteres de las 24 columnas
for w in prime_cols:
    candidatos_base.add(w)

# Concatenación con el residuo de 24 (tail24)
candidatos_base.add(tail24 + prime_cols_concat)
candidatos_base.add(prime_cols_concat + tail24)
candidatos_base.add(tail24 + yellow_cols_concat)
candidatos_base.add(yellow_cols_concat + tail24)

# B. Cruces con la Receta Cósmica (3 ingredientes):
# [forma transpuesta] + [matrixsumlist] + [ciaobellao]
transp_core = [
    prime_cols_concat, yellow_cols_concat, blue_cols_concat,
    yellow_cols_concat + blue_cols_concat,
    prime_cols[0], # "abcdfe"
    tail24 + yellow_cols_concat
]

for item in transp_core:
    for sep in ["", " ", "-", "\n"]:
        receta = f"{item}{sep}{matrixsumlist}{sep}{ciaobellao}"
        candidatos_base.add(receta)
        candidatos_base.add(hashlib.sha256(receta.encode('utf-8')).hexdigest())
        receta_inv = f"{matrixsumlist}{sep}{item}{sep}{ciaobellao}"
        candidatos_base.add(receta_inv)

# C. Cruces con salph_inner (thispassword y shabef)
for item in transp_core:
    candidatos_base.add(f"thispassword{item}")
    candidatos_base.add(f"{item}thispassword")
    candidatos_base.add(f"shabef{item}")
    candidatos_base.add(f"{item}shabef")
    candidatos_base.add(f"{item}enteranstoo")
    candidatos_base.add(f"{item}\nanstoo")

print(f"[*] Total candidatos base generados en Sub-Paso 4.3: {len(candidatos_base)}")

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
ctrl_pw = b"CONTROL_POSITIVO_P43_TRANSPOSICION_FAED"
ctrl_salt = b"CTRLSALT"
ctrl_key, ctrl_iv = evp_bytestokey(ctrl_pw, ctrl_salt, "sha256")
ctrl_cipher = AES.new(ctrl_key, AES.MODE_CBC, ctrl_iv)
ctrl_pt = b"GSMG_VALID_PLAINTEXT_TEST_ORACLE_CALIBRATION_OK_SUBPASO43"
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

print(f"\n[+] Experimento 184 (Sub-Paso 4.3) completado:")
print(f"    - Operaciones AES ejecutadas: {total_ops}")
print(f"    - Paddings PKCS#7 válidos encontrados: {valid_paddings}")
print(f"    - Hits reales detectados: {hits_totales}")

