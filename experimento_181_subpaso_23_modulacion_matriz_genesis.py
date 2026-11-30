#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 181: Sub-Paso 2.3 — Modulación y Transposición de la Matriz Génesis y MatrixSumList
mediante Yellow (9 celdas) y Blue (15 celdas) como Máscaras de Bits y Filtros.

Objetivo:
Cerrar el Punto 2 (Yellow 479 & Blue 484) al 100% evaluando la estructura combinatorial de las 24 celdas
coloreadas sobre:
1. Máscaras binarias de 24 bits (F73D92, 08C26D, 49BCEF, B64310, decimales 16199058, 574061).
2. Subcadenas de caracteres de la URL estos bits gobiernan (gsmg.io/theseedisplanted):
   - Amarillos (9): ".thdplntd", "thdplntd"
   - Azules (15): "gsmgio/eseeisae", "gsmgioeseeisae"
3. Particiones de dbbi por color:
   - Amarillas (9): "bhgfceeba"
   - Azules (15): "bbbbgaebhhffcci"
   - Concatenaciones: "bhgfceebabbbbgaebhhffcci", "bbbbgaebhhffccibhgfceeba"
4. Sumas de posiciones:
   - Amarillas: 143 (11*13)
   - Azules: 157 (primo)
   - Variantes: "143157", "157143", "143-157", "157-143", "143:157"
5. Modulación sobre matrixsumlist ("6108766549978798108108736759668"):
   - Extracción de dígitos amarillos vs azules
   - Suma de dígitos amarillos vs azules
6. Ensambles canónicos de la Receta Cósmica:
   [componente modulado] + [matrixsumlist] + [ciaobellao]
7. Evaluación multicapa sobre:
   - salph_inner (80B)
   - ct_cosmic.txt (1328B)
   - ct_p32_trailing.txt (80B)
8. Control positivo plantado verificado.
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

# Definición de las 24 celdas coloreadas y sus propiedades
# Índices 1-based en 'gsmg.io/theseedisplanted':
yellow_pos = [5, 9, 10, 15, 18, 19, 21, 22, 24]
blue_pos = [1, 2, 3, 4, 6, 7, 8, 11, 12, 13, 14, 16, 17, 20, 23]

url_seed = "gsmg.io/theseedisplanted"
matrixsumlist = "6108766549978798108108736759668"
ciaobellao = "ciaobellao"

# 1. Caracteres filtrados de la semilla
yellow_chars = "".join(url_seed[p-1] for p in yellow_pos) # ".thdplntd"
yellow_chars_nodot = yellow_chars.replace(".", "")        # "thdplntd"
blue_chars = "".join(url_seed[p-1] for p in blue_pos)     # "gsmgio/eseeisae"
blue_chars_noslash = blue_chars.replace("/", "")          # "gsmgioeseeisae"

# 2. Máscaras binarias de 24 bits
mask_blue1 = 0
for p in blue_pos:
    mask_blue1 |= (1 << (24 - p)) # MSB-first

mask_yellow1 = 0
for p in yellow_pos:
    mask_yellow1 |= (1 << (24 - p))

mask_blue1_lsb = 0
for p in blue_pos:
    mask_blue1_lsb |= (1 << (p - 1)) # LSB-first

mask_yellow1_lsb = 0
for p in yellow_pos:
    mask_yellow1_lsb |= (1 << (p - 1))

masks_hex = [
    f"{mask_blue1:06x}", f"{mask_blue1:06X}",
    f"{mask_yellow1:06x}", f"{mask_yellow1:06X}",
    f"{mask_blue1_lsb:06x}", f"{mask_blue1_lsb:06X}",
    f"{mask_yellow1_lsb:06x}", f"{mask_yellow1_lsb:06X}"
]
masks_dec = [
    str(mask_blue1), str(mask_yellow1),
    str(mask_blue1_lsb), str(mask_yellow1_lsb)
]

# 3. Sumas de posiciones
sum_y_pos = sum(yellow_pos) # 143
sum_b_pos = sum(blue_pos)   # 157
pos_sums = [
    f"{sum_y_pos}{sum_b_pos}", f"{sum_b_pos}{sum_y_pos}",
    f"{sum_y_pos}-{sum_b_pos}", f"{sum_b_pos}-{sum_y_pos}",
    f"{sum_y_pos}_{sum_b_pos}", f"{sum_b_pos}_{sum_y_pos}",
    f"{sum_y_pos} {sum_b_pos}", f"{sum_b_pos} {sum_y_pos}",
    str(sum_y_pos), str(sum_b_pos), str(sum_y_pos + sum_b_pos), str(abs(sum_b_pos - sum_y_pos))
]

# 4. dbbi particionado por color
dbbi_yellow = "bhgfceeba"
dbbi_blue = "bbbbgaebhhffcci"
dbbi_comb = [
    dbbi_yellow, dbbi_blue,
    dbbi_yellow + dbbi_blue, dbbi_blue + dbbi_yellow,
    f"{dbbi_yellow}_{dbbi_blue}", f"{dbbi_blue}_{dbbi_yellow}",
    f"{dbbi_yellow}-{dbbi_blue}", f"{dbbi_blue}-{dbbi_yellow}"
]

# 5. Modulación sobre matrixsumlist (31 caracteres)
msl_yellow_digits = "".join(matrixsumlist[p-1] for p in yellow_pos)
msl_blue_digits = "".join(matrixsumlist[p-1] for p in blue_pos)
sum_msl_yellow = sum(int(d) for d in msl_yellow_digits)
sum_msl_blue = sum(int(d) for d in msl_blue_digits)

msl_mod_forms = [
    msl_yellow_digits, msl_blue_digits,
    f"{msl_yellow_digits}{msl_blue_digits}", f"{msl_blue_digits}{msl_yellow_digits}",
    str(sum_msl_yellow), str(sum_msl_blue),
    f"{sum_msl_yellow}{sum_msl_blue}", f"{sum_msl_blue}{sum_msl_yellow}",
    str(sum_msl_yellow + sum_msl_blue), str(abs(sum_msl_blue - sum_msl_yellow))
]

# Construcción de Candidatos Base
candidatos_base = set()

# A. Elementos directos de modulación
for item in (
    [yellow_chars, yellow_chars_nodot, blue_chars, blue_chars_noslash] +
    masks_hex + masks_dec + pos_sums + dbbi_comb + msl_mod_forms
):
    candidatos_base.add(item)
    candidatos_base.add(hashlib.sha256(item.encode('utf-8')).hexdigest())

# B. Cruces con pares Yellow/Blue
for y in [yellow_chars, yellow_chars_nodot, "479", "143", dbbi_yellow, msl_yellow_digits]:
    for b in [blue_chars, blue_chars_noslash, "484", "157", dbbi_blue, msl_blue_digits]:
        for sep in ["", " ", "-", "_", ":"]:
            candidatos_base.add(f"{y}{sep}{b}")
            candidatos_base.add(f"{b}{sep}{y}")

# C. Ensambles con la Receta Cósmica (3 ingredientes canónicos):
# [elemento modulado] + [matrixsumlist] + [ciaobellao]
ing_modulados = (
    [yellow_chars, blue_chars, f"{yellow_chars}{blue_chars}"] +
    masks_hex[:4] + masks_dec[:2] +
    [f"{sum_y_pos}{sum_b_pos}", f"{sum_b_pos}{sum_y_pos}"] +
    [dbbi_yellow + dbbi_blue, dbbi_blue + dbbi_yellow] +
    [f"{msl_yellow_digits}{msl_blue_digits}"]
)

for ing in ing_modulados:
    for sep in ["", " ", "-", "\n"]:
        receta = f"{ing}{sep}{matrixsumlist}{sep}{ciaobellao}"
        candidatos_base.add(receta)
        candidatos_base.add(hashlib.sha256(receta.encode('utf-8')).hexdigest())
        receta_inv = f"{matrixsumlist}{sep}{ing}{sep}{ciaobellao}"
        candidatos_base.add(receta_inv)

# D. Cruces con salph_inner (thispassword y shabef)
for item in ing_modulados:
    candidatos_base.add(f"thispassword{item}")
    candidatos_base.add(f"{item}thispassword")
    candidatos_base.add(f"shabef{item}")
    candidatos_base.add(f"{item}shabef")

print(f"[*] Total candidatos base generados en Sub-Paso 2.3: {len(candidatos_base)}")

# Multiplicación D2 (4 modos: raw, sha256 hex, sha256 bin, double sha256)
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

# Añadir también máscaras de 3 bytes crudos (24 bits) y extendidos a 32 bytes
for m_val in [mask_blue1, mask_yellow1, mask_blue1_lsb, mask_yellow1_lsb]:
    b3 = m_val.to_bytes(3, 'big')
    candidatos_transformados.append((b3, f"mask_3b: {b3.hex()}"))
    # Repetido periódicamente a 32B
    b32 = (b3 * 11)[:32]
    candidatos_transformados.append((b32, f"mask_rep32: {b3.hex()}"))

# Control positivo plantado para calibración estricta
ctrl_pw = b"CONTROL_POSITIVO_P23_MODULACION_GENESIS"
ctrl_salt = b"CTRLSALT"
ctrl_key, ctrl_iv = evp_bytestokey(ctrl_pw, ctrl_salt, "sha256")
ctrl_cipher = AES.new(ctrl_key, AES.MODE_CBC, ctrl_iv)
ctrl_pt = b"GSMG_VALID_PLAINTEXT_TEST_ORACLE_CALIBRATION_OK_SUBPASO23"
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

print(f"\n[+] Experimento 181 (Sub-Paso 2.3) completado:")
print(f"    - Operaciones AES ejecutadas: {total_ops}")
print(f"    - Paddings PKCS#7 válidos encontrados: {valid_paddings}")
print(f"    - Hits reales detectados: {hits_totales}")

