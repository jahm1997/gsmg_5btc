#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 180: Sub-Paso 2.2 — Curva Elíptica SECP256k1 con Yellow (479) y Blue (484).

Enfoque:
1. Puntos en la curva elíptica SECP256k1:
   - P_479 = 479 * G
   - P_484 = 484 * G
   - P_5 = 5 * G (diferencia 484 - 479)
   - P_963 = 963 * G (suma 479 + 484)
   - P_231836 = 231836 * G (producto 479 * 484)
   - Puntos de los 9 primos amarillos individuales: 11, 23, 29, 47, 61, 67, 73, 79, 89
   - Puntos de los 15 primos azules individuales: 2, 3, 5, 7, 13, 17, 19, 31, 37, 41, 43, 53, 59, 71, 83
   - Combinaciones lineales en el grupo: k = (a*479 + b*484) mod N para a,b in [-10, 10]
   - Escalares derivados por hash: k = int(SHA256(item)) mod N
2. Verificación directa sobre Wallets Bitcoin:
   - Target GSMG: 1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe
   - Target Lucy: 17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa
   - Comprobación de cada escalar en formato comprimido y descomprimido.
3. Extracción de coordenadas afines (X, Y) y claves públicas (33B comprimida, 65B descomprimida):
   - Coordenadas X en crudo (32 bytes) y en hex (64 caracteres)
   - Coordenadas Y en crudo (32 bytes) y en hex
   - Claves públicas comprimidas en bytes (33B) y en hex (66 chars)
   - Hashes SHA-256 y RIPEMD160 de las claves públicas y coordenadas
   - Operaciones afines entre coordenadas: X_479 ^ X_484, (X_479 + X_484) mod N, X_479 || X_484
4. Ensambles con la Receta Cósmica y salph_inner:
   - [Punto/Coordenada] + [matrixsumlist] + [ciaobellao]
   - Variantes con separadores formales ("", " ", "-", "_", "\n")
   - Variantes bajo shabef (hashear antes de concatenar)
5. Evaluación simultánea sobre los tres oráculos:
   - salph_inner (80B)
   - ct_cosmic.txt (1328B)
   - ct_p32_trailing.txt (80B)
6. KDFs probados:
   - OpenSSL EVP_BytesToKey con SHA-256 (-md sha256)
   - OpenSSL EVP_BytesToKey con MD5 (-md md5)
   - AES-256-CBC con clave cruda (32B) e IV derivado
7. Control positivo plantado verificado.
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
P32_FILE = os.path.join(BASE_DIR, "ct_p32_trailing.txt")

TARGET_GSMG = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
TARGET_LUCY = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"
SECP256K1_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141

# Cargar oráculos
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

# Generación de Puntos Elípticos
G = ecdsa.SECP256k1.generator

yellow_primes = [11, 23, 29, 47, 61, 67, 73, 79, 89]
blue_primes = [2, 3, 5, 7, 13, 17, 19, 31, 37, 41, 43, 53, 59, 71, 83]

scalars_to_check = set()
# 1. Escalares aritméticos directos
scalars_to_check.update([479, 484, 5, 963, 231836])
# 2. Primos individuales
scalars_to_check.update(yellow_primes)
scalars_to_check.update(blue_primes)
# 3. Combinaciones lineales a*479 + b*484 mod N para a,b in [-10, 10]
for a in range(-10, 11):
    for b in range(-10, 11):
        if a == 0 and b == 0: continue
        val = (a * 479 + b * 484) % SECP256K1_N
        scalars_to_check.add(val)

# 4. Hashes de números y cadenas canónicas
for s in ["479", "484", "479484", "484479", "479-484", "484-479", "5", "963", "231836", "yellow", "blue"]:
    h_int = int.from_bytes(hashlib.sha256(s.encode('utf-8')).digest(), 'big') % SECP256K1_N
    scalars_to_check.add(h_int)

print(f"[*] Total escalares únicos a evaluar sobre Wallets y Curva: {len(scalars_to_check)}")

# A. Verificación directa sobre Wallets GSMG y Lucy
wallet_hits = 0
for k in scalars_to_check:
    k_bytes = k.to_bytes(32, 'big')
    addr_c = privkey_to_address(k_bytes, True)
    addr_u = privkey_to_address(k_bytes, False)
    if addr_c in (TARGET_GSMG, TARGET_LUCY) or addr_u in (TARGET_GSMG, TARGET_LUCY):
        print(f"\n[!!!] ¡VICTORIA DIRECTA EN WALLET! k={k} ({hex(k)})")
        print(f"      Address C: {addr_c}, Address U: {addr_u}")
        wallet_hits += 1

if wallet_hits == 0:
    print("[+] Verificación directa de Wallets completada: 0 coincidencias en escalares simples/lineales.")

# B. Puntos clave para extracción de contraseñas
key_scalars = {
    "P_yellow_479": 479,
    "P_blue_484": 484,
    "P_diff_5": 5,
    "P_sum_963": 963,
    "P_prod_231836": 231836
}

# Añadir los 9 primos amarillos y 15 azules
for p in yellow_primes:
    key_scalars[f"P_yprime_{p}"] = p
for p in blue_primes:
    key_scalars[f"P_bprime_{p}"] = p

points_info = {}
for name, k in key_scalars.items():
    P = k * G
    x = P.x()
    y = P.y()
    x_bytes = x.to_bytes(32, 'big')
    y_bytes = y.to_bytes(32, 'big')
    pub_c = (b'\x02' if y % 2 == 0 else b'\x03') + x_bytes
    pub_u = b'\x04' + x_bytes + y_bytes
    h160 = hashlib.new('ripemd160', hashlib.sha256(pub_c).digest()).digest()
    points_info[name] = {
        "x": x,
        "y": y,
        "x_bytes": x_bytes,
        "y_bytes": y_bytes,
        "x_hex": x_bytes.hex(),
        "y_hex": y_bytes.hex(),
        "pub_c": pub_c,
        "pub_c_hex": pub_c.hex(),
        "pub_u_hex": pub_u.hex(),
        "h160_hex": h160.hex()
    }

print(f"[*] Puntos elípticos calculados: {len(points_info)}")
print(f"    P_yellow_479 X: {points_info['P_yellow_479']['x_hex'][:32]}...")
print(f"    P_blue_484   X: {points_info['P_blue_484']['x_hex'][:32]}...")
print(f"    P_diff_5     X: {points_info['P_diff_5']['x_hex'][:32]}...")

# Construcción del Espacio de Contraseñas Criptográficas
candidatos_base = set()

# 1. Coordenadas directas en hex y representaciones
for name, data in points_info.items():
    candidatos_base.add(data["x_hex"])
    candidatos_base.add(data["x_hex"].upper())
    candidatos_base.add(data["pub_c_hex"])
    candidatos_base.add(data["pub_c_hex"].upper())
    candidatos_base.add(data["h160_hex"])
    
# 2. Operaciones afines entre P_yellow y P_blue
x_y = points_info["P_yellow_479"]["x"]
x_b = points_info["P_blue_484"]["x"]

# Concatenaciones
candidatos_base.add(points_info["P_yellow_479"]["x_hex"] + points_info["P_blue_484"]["x_hex"])
candidatos_base.add(points_info["P_blue_484"]["x_hex"] + points_info["P_yellow_479"]["x_hex"])
candidatos_base.add(points_info["P_yellow_479"]["pub_c_hex"] + points_info["P_blue_484"]["pub_c_hex"])
candidatos_base.add(points_info["P_blue_484"]["pub_c_hex"] + points_info["P_yellow_479"]["pub_c_hex"])

# XOR y aritmética modular de coordenadas
x_xor = (x_y ^ x_b).to_bytes(32, 'big')
x_add = ((x_y + x_b) % SECP256K1_N).to_bytes(32, 'big')
x_sub = ((x_b - x_y) % SECP256K1_N).to_bytes(32, 'big')

candidatos_base.add(x_xor.hex())
candidatos_base.add(x_add.hex())
candidatos_base.add(x_sub.hex())

# 3. Ensambles con la Receta Cósmica canónica (3 ingredientes):
# [punto/coordenada] + [matrixsumlist] + [ciaobellao]
matrixsumlist = "6108766549978798108108736759668"
ciaobellao = "ciaobellao"

core_points = ["P_yellow_479", "P_blue_484", "P_diff_5", "P_sum_963", "P_prod_231836"]
for p_name in core_points:
    for rep in [points_info[p_name]["x_hex"], points_info[p_name]["pub_c_hex"], points_info[p_name]["h160_hex"]]:
        for sep in ["", " ", "-", "\n"]:
            receta = f"{rep}{sep}{matrixsumlist}{sep}{ciaobellao}"
            candidatos_base.add(receta)
            receta_inv = f"{matrixsumlist}{sep}{rep}{sep}{ciaobellao}"
            candidatos_base.add(receta_inv)

# 4. Ensamble con salph_inner (shabef)
for p_name in core_points:
    x_h = points_info[p_name]["x_hex"]
    # shabef: hashear antes de concatenar
    candidatos_base.add(hashlib.sha256(x_h.encode('utf-8')).hexdigest())
    candidatos_base.add(f"shabef{x_h}")
    candidatos_base.add(f"{x_h}shabef")

print(f"[*] Total candidatos base generados: {len(candidatos_base)}")

# Multiplicación D2 (4 formas: raw, sha256 hex, sha256 bin, double sha256)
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

# Añadir también los bytes binarios puros de coordenadas (32 bytes) directamente
for name in core_points:
    candidatos_transformados.append((points_info[name]["x_bytes"], f"x_bytes: {name}"))
    candidatos_transformados.append((points_info[name]["y_bytes"], f"y_bytes: {name}"))
    candidatos_transformados.append((points_info[name]["pub_c"], f"pub_c_bytes: {name}"))

candidatos_transformados.append((x_xor, "x_xor_bytes"))
candidatos_transformados.append((x_add, "x_add_bytes"))
candidatos_transformados.append((x_sub, "x_sub_bytes"))

# Control positivo plantado para calibración estricta
ctrl_pw = b"CONTROL_POSITIVO_P22_SECP256K1"
ctrl_salt = b"CTRLSALT"
ctrl_key, ctrl_iv = evp_bytestokey(ctrl_pw, ctrl_salt, "sha256")
ctrl_cipher = AES.new(ctrl_key, AES.MODE_CBC, ctrl_iv)
ctrl_pt = b"GSMG_VALID_PLAINTEXT_TEST_ORACLE_CALIBRATION_OK_1234567890"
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

print(f"\n[+] Experimento 180 (Sub-Paso 2.2) completado:")
print(f"    - Operaciones AES ejecutadas: {total_ops}")
print(f"    - Paddings PKCS#7 válidos encontrados: {valid_paddings}")
print(f"    - Hits reales detectados: {hits_totales}")

