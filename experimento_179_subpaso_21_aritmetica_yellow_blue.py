#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 179: Sub-Paso 2.1 — Aritmética Fundamental entre Yellow (479) y Blue (484)
contra ct_salphaseion.txt (salph_inner) y ct_cosmic.txt (receta cósmica).

Enfoque:
"Yellow has a number and so does Blue"
- Yellow = 479 (suma de los 9 primos en celdas amarillas, número primo)
- Blue = 484 (suma de los 15 primos en celdas azules, 22^2, capicúa)
Operaciones:
1. Resta: 484 - 479 = 5 (los 5 BTC del puzzle)
2. Producto: 479 * 484 = 231836
3. Suma: 479 + 484 = 963
4. Cociente / Módulos: 484 % 479 = 5
5. Variantes de concatenación con separadores formales:
   - "479-484", "484-479", "479:484", "479 484", "479,484", "479_484"
6. Ensambles de la Receta Cósmica (3 ingredientes canónicos):
   [yellowblueprimes] + [matrixsumlist] + [ciaobellao]
7. Evaluación simultánea sobre salph_inner (80B) y ct_cosmic.txt (1328B).
8. Oráculo Multicapa con control positivo plantado.
"""

import os
import sys
import base64
import hashlib
import ecdsa
import base58
from Crypto.Cipher import AES

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
SALPH_FILE = os.path.join(BASE_DIR, "ct_salphaseion.txt")
COSMIC_FILE = os.path.join(BASE_DIR, "ct_cosmic.txt")

TARGET_GSMG = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
TARGET_LUCY = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"
SECP256K1_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141

# Cargar salph_inner
with open(SALPH_FILE, "r", encoding="utf-8") as f:
    salph_raw = base64.b64decode(f.read().strip())
SALPH_SALT = salph_raw[8:16]
SALPH_CT = salph_raw[16:]

# Cargar ct_cosmic
with open(COSMIC_FILE, "r", encoding="utf-8") as f:
    cosmic_raw = base64.b64decode(f.read().strip())
COSMIC_SALT = cosmic_raw[8:16]
COSMIC_CT = cosmic_raw[16:]

print(f"[*] Candados cargados:")
print(f"    salph_inner: salt={SALPH_SALT.hex()}, ct={len(SALPH_CT)}B")
print(f"    ct_cosmic  : salt={COSMIC_SALT.hex()}, ct={len(COSMIC_CT)}B")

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
    # Claves SECP256k1 de 32B (en salph_inner o cosmic)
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
        k1_int = int.from_bytes(pt[:32], 'big')
        k2_int = int.from_bytes(pt[32:], 'big')
        if 0 < k1_int < SECP256K1_N and 0 < k2_int < SECP256K1_N:
            addr1_c = privkey_to_address(pt[:32], True)
            addr2_c = privkey_to_address(pt[32:], True)
            if addr1_c in (TARGET_GSMG, TARGET_LUCY) or addr2_c in (TARGET_GSMG, TARGET_LUCY):
                print(f"\n[!!!] VICTORIA TOTAL (2 CLAVES): Encontradas en {target_name}!")
                print(f"      k1 = {pt[:32].hex()} -> {addr1_c}")
                print(f"      k2 = {pt[32:].hex()} -> {addr2_c}")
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

    # Texto legible (ratio >= 0.65 o racha >= 24)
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

# Ingredientes confirmados
matrixsumlist = "6108766549978798108108736759668"
ciaobellao = "ciaobellao"

# Generación de formas aritméticas de yellowblueprimes
ybp_aritm = set()

# Aritmética directa
ybp_aritm.add("5")
ybp_aritm.add("231836")
ybp_aritm.add("963")
ybp_aritm.add("484-479")
ybp_aritm.add("479-484")
ybp_aritm.add("479*484")
ybp_aritm.add("484*479")
ybp_aritm.add("479+484")
ybp_aritm.add("484+479")

# Formas numéricas con separadores estándar
for sep in ["", " ", "-", "_", ":", "/", ","]:
    ybp_aritm.add(f"479{sep}484")
    ybp_aritm.add(f"484{sep}479")
    ybp_aritm.add(f"yellow479{sep}blue484")
    ybp_aritm.add(f"blue484{sep}yellow479")

candidatos_base = set()

# 1. Las formas aritméticas como contraseñas directas
for val in ybp_aritm:
    candidatos_base.add(val)
    candidatos_base.add(hashlib.sha256(val.encode('utf-8')).hexdigest())

# 2. Las formas aritméticas dentro de la Receta Cósmica (3 ingredientes):
# Orden oficial: yellowblueprimes + matrixsumlist + lastwordsbeforearchichoice
for val in ybp_aritm:
    for sep in ["", " ", "-", "\n"]:
        receta_3 = f"{val}{sep}{matrixsumlist}{sep}{ciaobellao}"
        candidatos_base.add(receta_3)
        candidatos_base.add(hashlib.sha256(receta_3.encode('utf-8')).hexdigest())
        
        # Variación con matrixsumlist primero
        receta_inv = f"{matrixsumlist}{sep}{val}{sep}{ciaobellao}"
        candidatos_base.add(receta_inv)

# 3. Cruces específicos con salph_inner (thispassword + ybp)
for tp in ["thispassword", "this password"]:
    for val in ["5", "231836", "963", "479484", "484479", "479-484"]:
        candidatos_base.add(f"{tp}{val}")
        candidatos_base.add(f"{val}{tp}")

print(f"[*] Total candidatos base generados: {len(candidatos_base)}")

# Multiplicación D2 (4 formas)
candidatos_transformados = []
for cand in candidatos_base:
    b_cand = cand.encode('utf-8', errors='ignore')
    h1 = hashlib.sha256(b_cand).hexdigest()
    d1 = hashlib.sha256(b_cand).digest()
    h2 = hashlib.sha256(h1.encode('utf-8')).hexdigest()
    
    candidatos_transformados.append((b_cand, f"raw: {cand[:30]}"))
    candidatos_transformados.append((h1.encode('utf-8'), f"hex(sha256): {cand[:30]}"))
    candidatos_transformados.append((d1, f"bin(sha256): {cand[:30]}"))
    candidatos_transformados.append((h2.encode('utf-8'), f"double_hex: {cand[:30]}"))

# Control positivo plantado para ambos candados
control_k1 = bytes.fromhex("18e14a7b6a307f426a94f8114701e7c8e774e7f9a47e2c2035db29a206321725")
control_k2 = bytes.fromhex("e9873d79c6d87dc0fb6a5778633389f4453213303da61f20bd67fc233aa33262")
control_pt = control_k1 + control_k2
control_pad = 16
control_pt_padded = control_pt + bytes([control_pad]) * control_pad
control_pw = b"CONTROL_POSITIVO_YBP_21"
ctrl_k, ctrl_iv = evp_bytestokey(control_pw, SALPH_SALT, "sha256")
ctrl_cipher = AES.new(ctrl_k, AES.MODE_CBC, ctrl_iv)
control_ct = ctrl_cipher.encrypt(control_pt_padded)

candidatos_transformados.append((control_pw, "CONTROL_POSITIVO_VERIFY"))

print(f"[*] Total vectores tras D2: {len(candidatos_transformados)}")
print(f"[*] Iniciando barrido dual sobre salph_inner y ct_cosmic...")

total_ops = 0
padding_ok_salph = 0
padding_ok_cosmic = 0
control_seen = False
real_hits = 0

for pw_bytes, desc in candidatos_transformados:
    is_control = (pw_bytes == control_pw)
    
    # 1. Probar contra salph_inner
    target_salph = control_ct if is_control else SALPH_CT
    for md in ("sha256", "md5"):
        total_ops += 1
        k, iv = evp_bytestokey(pw_bytes, SALPH_SALT, md)
        cipher = AES.new(k, AES.MODE_CBC, iv)
        try:
            pt = cipher.decrypt(target_salph)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                padding_ok_salph += 1
                unpadded = pt[:-pad]
                if is_control:
                    control_seen = True
                    print(f"[+] Control positivo verificado exitosamente en salph_inner.")
                else:
                    info = f"{desc} | salph_inner | KDF={md}"
                    if evaluate_plaintext(unpadded, "salph_inner", info):
                        real_hits += 1
        except Exception:
            pass

    # 2. Probar contra ct_cosmic (si no es el control positivo)
    if not is_control:
        for md in ("sha256", "md5"):
            total_ops += 1
            k, iv = evp_bytestokey(pw_bytes, COSMIC_SALT, md)
            cipher = AES.new(k, AES.MODE_CBC, iv)
            try:
                pt = cipher.decrypt(COSMIC_CT)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                    padding_ok_cosmic += 1
                    unpadded = pt[:-pad]
                    info = f"{desc} | ct_cosmic | KDF={md}"
                    if evaluate_plaintext(unpadded, "ct_cosmic", info):
                        real_hits += 1
            except Exception:
                pass

print(f"\n=======================================================")
print(f"[*] BALANCE FINAL SUB-PASO 2.1:")
print(f"    Operaciones AES ejecutadas  : {total_ops:,}")
print(f"    Padding PKCS#7 salph_inner  : {padding_ok_salph}")
print(f"    Padding PKCS#7 ct_cosmic    : {padding_ok_cosmic}")
print(f"    Control positivo visto      : {'SI (EXITOSO)' if control_seen else 'NO (ERROR)'}")
print(f"    Aciertos reales             : {real_hits}")
print(f"=======================================================")

