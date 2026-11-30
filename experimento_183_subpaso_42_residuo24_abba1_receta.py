#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 183: Sub-Paso 4.2 — Cruce del Residuo de 24 Caracteres con abba1 (matrixsumlist) y salph_inner.

Objetivo:
Investigar si el residuo terminal de 24 caracteres de faed (tail24 = "ibibbibdcbahaidhfahiihic" y head24):
1. Actúa como el ingrediente canónico de 24 caracteres para la Receta Cósmica cruzado con abba1 ("matrixsumlist" / "6108766549978798108108736759668") y ciaobellao.
2. Es la clave o componente directo para salph_inner bajo la regla shabef y el delimitador terminal enter (abba2):
   - sha256(tail24) + sha256(enter) + sha256(anstoo)
   - sha256(tail24 + enter + anstoo)
   - Cruces con thispassword (cfob)
3. Conversión numérica de los 24 caracteres (alfabeto a..i -> 1..9 y 0..8):
   - Dígitos: "929229243218194861899893" (1-based) y "818118132107083750788782" (0-based)
   - Bytes empaquetados y hashes correspondientes
4. Oráculo multicapa sobre salph_inner (80B), ct_cosmic (1328B) y ct_p32_trailing (80B).
5. Control positivo plantado verificado.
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

chunks = sopa_raw.split('z')
c0 = chunks[0]
faed = c0[91+104:]
tail24 = faed[546:570]
head24 = faed[:24]

# abba1 decodificado es "matrixsumlist"
abba1_text = "matrixsumlist"
msl_value = "6108766549978798108108736759668"
ciaobellao = "ciaobellao"

# abba2 decodificado es "enter"
abba2_text = "enter"

print(f"[*] Componentes cargados:")
print(f"    tail24 : {tail24}")
print(f"    head24 : {head24}")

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

# Variantes numéricas de tail24 y head24
def to_digits_1b(s): return "".join(str(ord(c) - ord('a') + 1) for c in s)
def to_digits_0b(s): return "".join(str(ord(c) - ord('a')) for c in s)

tail24_d1 = to_digits_1b(tail24)
tail24_d0 = to_digits_0b(tail24)
head24_d1 = to_digits_1b(head24)
head24_d0 = to_digits_0b(head24)

candidatos_base = set()

# 1. Residuos en texto y dígitos
for r in [tail24, head24, tail24_d1, tail24_d0, head24_d1, head24_d0]:
    candidatos_base.add(r)
    candidatos_base.add(hashlib.sha256(r.encode('utf-8')).hexdigest())

# 2. Cruce con abba1 (matrixsumlist y su valor numérico)
for r in [tail24, head24, tail24_d1, tail24_d0]:
    for m in [abba1_text, msl_value]:
        for sep in ["", " ", "-", "_", ":", "\n"]:
            candidatos_base.add(f"{r}{sep}{m}")
            candidatos_base.add(f"{m}{sep}{r}")

# 3. Ensambles de la Receta Cósmica (3 ingredientes):
# [r24] + [matrixsumlist] + [ciaobellao]
for r in [tail24, head24, tail24_d1, tail24_d0]:
    for m in [msl_value, abba1_text]:
        for sep in ["", " ", "-", "\n"]:
            receta = f"{r}{sep}{m}{sep}{ciaobellao}"
            candidatos_base.add(receta)
            candidatos_base.add(hashlib.sha256(receta.encode('utf-8')).hexdigest())
            receta_inv = f"{m}{sep}{r}{sep}{ciaobellao}"
            candidatos_base.add(receta_inv)

# 4. Cruces con la estructura shabef y enter (abba2)
# Simetría: shabef ourfirsthintisyourlastcommand ... abba2 ... shabef anstoo
for r in [tail24, head24, tail24_d1]:
    h_r = hashlib.sha256(r.encode('utf-8')).hexdigest()
    
    # Con enter literal y con \n
    for ent in [abba2_text, "\n", "\r\n"]:
        h_ent = hashlib.sha256(ent.encode('utf-8')).hexdigest()
        
        # Con anstoo
        for ans in ["ciaobellao", "ans", "anstoo", "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"]:
            h_ans = hashlib.sha256(ans.encode('utf-8')).hexdigest()
            
            # Fórmulas shabef
            candidatos_base.add(f"{h_r}{h_ent}{h_ans}")
            candidatos_base.add(f"{h_r}{h_ans}")
            candidatos_base.add(f"{r}{ent}{ans}")
            candidatos_base.add(f"{r}{ans}")
            candidatos_base.add(hashlib.sha256(f"{r}{ent}{ans}".encode('utf-8')).hexdigest())

# 5. Cruces con thispassword (cfob)
for r in [tail24, head24, tail24_d1]:
    candidatos_base.add(f"thispassword{r}")
    candidatos_base.add(f"{r}thispassword")
    candidatos_base.add(f"this password {r}")

print(f"[*] Total candidatos base generados en Sub-Paso 4.2: {len(candidatos_base)}")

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
ctrl_pw = b"CONTROL_POSITIVO_P42_RESIDUO24_ABBA1"
ctrl_salt = b"CTRLSALT"
ctrl_key, ctrl_iv = evp_bytestokey(ctrl_pw, ctrl_salt, "sha256")
ctrl_cipher = AES.new(ctrl_key, AES.MODE_CBC, ctrl_iv)
ctrl_pt = b"GSMG_VALID_PLAINTEXT_TEST_ORACLE_CALIBRATION_OK_SUBPASO42"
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

print(f"\n[+] Experimento 183 (Sub-Paso 4.2) completado:")
print(f"    - Operaciones AES ejecutadas: {total_ops}")
print(f"    - Paddings PKCS#7 válidos encontrados: {valid_paddings}")
print(f"    - Hits reales detectados: {hits_totales}")

