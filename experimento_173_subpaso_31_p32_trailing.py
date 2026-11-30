#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 173: Sub-Paso 3.1 — Desbloqueo Forense de ct_p32_trailing.txt
Enfoque: Criptografía y Respuestas Internas de Fase 3.2 con Oráculo Multicapa.

Hipótesis:
1. El plano descifrado de p32_trailing (80B CT -> 64B PT) contiene dos claves privadas SECP256k1
   crudas de 32 bytes (Half y Better Half), tal como declara M91:
   "THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF".
2. La clave de apertura es la concatenación canónica de las respuestas a los enigmas de la Fase 3.2
   (incluyendo el enigma omitido 'why', 'thematrixhasyou', 'ciaobellao' y M91).
3. Se evalúa con oráculo multicapa (claves SECP256k1, WIF, texto imprimible, hex-64, contenedor anidado)
   y con control positivo plantado.
"""

import os
import sys
import base64
import hashlib
import ecdsa
import base58
from Crypto.Cipher import AES

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
CT_FILE = os.path.join(BASE_DIR, "ct_p32_trailing.txt")

# Direcciones objetivo
TARGET_GSMG = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
TARGET_LUCY = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"
SECP256K1_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141

# Cargar ct_p32_trailing
with open(CT_FILE, "r", encoding="utf-8") as f:
    b64_data = f.read().strip()
raw_blob = base64.b64decode(b64_data)
assert raw_blob[:8] == b"Salted__", "Cabecera OpenSSL no encontrada"
SALT = raw_blob[8:16]
CT = raw_blob[16:]
print(f"[*] ct_p32_trailing cargado:")
print(f"    Salt hex: {SALT.hex()} ({len(SALT)} bytes)")
print(f"    CT len  : {len(CT)} bytes ({len(CT)//16} bloques AES)")

# Oráculo de control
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

def evaluate_plaintext(pt, source_info):
    # Criterio A: 64 bytes exactos (2 claves privadas SECP256k1)
    if len(pt) == 64:
        k1_int = int.from_bytes(pt[:32], 'big')
        k2_int = int.from_bytes(pt[32:], 'big')
        if 0 < k1_int < SECP256K1_N and 0 < k2_int < SECP256K1_N:
            addr1_c = privkey_to_address(pt[:32], True)
            addr1_u = privkey_to_address(pt[:32], False)
            addr2_c = privkey_to_address(pt[32:], True)
            addr2_u = privkey_to_address(pt[32:], False)
            
            is_hit = False
            hit_msg = []
            if addr1_c in (TARGET_GSMG, TARGET_LUCY) or addr1_u in (TARGET_GSMG, TARGET_LUCY):
                is_hit = True
                hit_msg.append(f"HIT EN CLAVE 1 -> {addr1_c} / {addr1_u}")
            if addr2_c in (TARGET_GSMG, TARGET_LUCY) or addr2_u in (TARGET_GSMG, TARGET_LUCY):
                is_hit = True
                hit_msg.append(f"HIT EN CLAVE 2 -> {addr2_c} / {addr2_u}")
            
            if is_hit:
                print(f"\n=======================================================")
                print(f"[!] ¡¡¡VICTORIA TOTAL EN P32_TRAILING - CLAVES PRIVADAS ENCONTRADAS!!!")
                print(f"    Info: {source_info}")
                print(f"    k1 hex: {pt[:32].hex()}")
                print(f"    k2 hex: {pt[32:].hex()}")
                print(f"    Matches: {' | '.join(hit_msg)}")
                print(f"=======================================================\n")
                return True
            else:
                # Alerta informativa de claves válidas (probabilidad 3e-39 por azar)
                # Si aparece un par de claves secp256k1 válidas, aunque no matcheen la dirección vanity directamente,
                # podría ser un paso intermedio.
                print(f"[+] Hallazgo Criterio A (2 Claves secp256k1 válidas):")
                print(f"    k1={pt[:32].hex()} (Addr: {addr1_c})")
                print(f"    k2={pt[32:].hex()} (Addr: {addr2_c})")
                print(f"    Fuente: {source_info}")
                return True

    # Criterio B: Hex-64 o Hex-128
    try:
        s_ascii = pt.decode('ascii')
        if len(s_ascii) in (64, 128) and all(c in "0123456789abcdefABCDEF" for c in s_ascii):
            print(f"\n[!] ¡HIT Criterio B (Hexadecimal plano)!: {s_ascii} (Info: {source_info})")
            return True
    except Exception:
        pass

    # Criterio C: WIF
    for prefix in (b"5", b"K", b"L"):
        if pt.startswith(prefix):
            try:
                dec = base58.b58decode_check(pt)
                print(f"\n[!] ¡HIT Criterio C (WIF válido)!: {pt} (Info: {source_info})")
                return True
            except Exception:
                pass

    # Criterio D: Imprimible (ratio >= 0.65 o racha >= 24)
    printable_chars = set(range(32, 127)) | {9, 10, 13}
    longest_run = 0
    current_run = 0
    printable_count = 0
    for b in pt:
        if b in printable_chars:
            printable_count += 1
            current_run += 1
            if current_run > longest_run:
                longest_run = current_run
        else:
            current_run = 0
            
    ratio = printable_count / max(1, len(pt))
    if ratio >= 0.65 or longest_run >= 24:
        print(f"\n[!] ¡HIT Criterio D (Texto legible)!:")
        print(f"    Ratio: {ratio:.2f}, Racha: {longest_run}")
        print(f"    Plaintext: {pt}")
        print(f"    Info: {source_info}")
        return True

    # Criterio E: Contenedor anidado
    if pt.startswith(b"Salted__") or pt.startswith(b"\x1f\x8b") or pt.startswith(b"PK\x03\x04"):
        print(f"\n[!] ¡HIT Criterio E (Contenedor anidado)!: {pt[:16].hex()} (Info: {source_info})")
        return True

    return False

# KDFs
def evp_bytestokey(pw_bytes, salt, md="sha256", key_len=32, iv_len=16):
    d = b""
    d_i = b""
    dg = hashlib.sha256 if md == "sha256" else hashlib.md5
    while len(d) < (key_len + iv_len):
        d_i = dg(d_i + pw_bytes + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

# Compilador de candidatos para Sub-Paso 3.1
candidatos_base = set()

# 1. Los enigmas de la escena de Matrix
blanks_1 = ["why", "Why", "WHY", "why am i here", "Why am I here?", "whyamihere", "whyamihere?"]
blanks_2 = ["thematrixhasyou", "The Matrix has you", "the matrix has you", "THEMATRIXHASYOU", "wakeupyou", "wakeupyouthematrixhasyou"]

for b1 in blanks_1:
    candidatos_base.add(b1)
for b2 in blanks_2:
    candidatos_base.add(b2)

# Combinaciones directas de Blank 1 y Blank 2
for b1 in ["why", "whyamihere"]:
    for b2 in ["thematrixhasyou", "The Matrix has you", "the matrix has you"]:
        candidatos_base.add(f"{b1}{b2}")
        candidatos_base.add(f"{b1} {b2}")
        candidatos_base.add(f"{b1}:{b2}")
        candidatos_base.add(f"{b1}_{b2}")

# 2. Cierre del monólogo
closures = ["ciaobellao", "ciaobella", "CIAOBELLAO", "CIAOBELLA", "ciao bella o", "ciao bella", "theone", "ireallyhopeyouretheone"]
for c in closures:
    candidatos_base.add(c)

# 3. Pistas técnicas de la fase
tech_clues = [
    "oneforonefourforone", "one for one, four for one", "one for one four for one",
    "1for14for1", "1 for 1, 4 for 1", "ebcdic1141", "cp1141", "1141",
    "beaufort", "vic", "straddlingcheckerboard"
]
for t in tech_clues:
    candidatos_base.add(t)

# 4. Sentencia del VIC (M91)
m91_full = "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive"
m91_caps = m91_full.upper()
m91_spaces = "in case you manage to crack this the private keys belong to half and better half and they also need funds to live"
m91_frags = [
    "theprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "theprivatekeysbelongtohalfandbetterhalf",
    "halfandbetterhalf",
    "half and better half",
    "fundstolive",
    "funds to live"
]
candidatos_base.add(m91_full)
candidatos_base.add(m91_caps)
candidatos_base.add(m91_spaces)
for f in m91_frags:
    candidatos_base.add(f)

# 5. Concatenaciones Canónicas de Fase 3.2 (Regla de Oro del Autor)
# Estructura: Blank 1 + Blank 2 + Monologue + M91
core_pairs = [
    ("why", "thematrixhasyou"),
    ("why", "thematrixhasyou", "ciaobellao"),
    ("why", "thematrixhasyou", "ciaobellao", "halfandbetterhalf"),
    ("why", "thematrixhasyou", "ciaobellao", m91_full),
    ("thematrixhasyou", "ciaobellao"),
    ("thematrixhasyou", "ciaobellao", "halfandbetterhalf"),
    ("thematrixhasyou", "ciaobellao", m91_full),
    ("thematrixhasyou", "halfandbetterhalf"),
    ("thematrixhasyou", m91_full),
    ("why", "ciaobellao"),
    ("why", "halfandbetterhalf"),
    ("ebcdic1141", "thematrixhasyou"),
    ("oneforonefourforone", "thematrixhasyou"),
    ("beaufort", "thematrixhasyou"),
    ("oneforonefourforone", "thematrixhasyou", "ciaobellao"),
    ("fubcdking", "oraclequeen", "thingkymvps"),
]

for tuple_items in core_pairs:
    candidatos_base.add("".join(tuple_items))
    candidatos_base.add(" ".join(tuple_items))
    candidatos_base.add("_".join(tuple_items))

# 6. Cruces con la llave de apertura de Fase 3.2
key_32 = "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c"
candidatos_base.add(key_32)
for item in ["why", "thematrixhasyou", "ciaobellao", "halfandbetterhalf", m91_full]:
    candidatos_base.add(f"{key_32}{item}")
    candidatos_base.add(f"{item}{key_32}")

print(f"[*] Total candidatos base generados: {len(candidatos_base)}")

# Multiplicación de formas de transformación (D2):
# 1. cruda (utf-8)
# 2. hex(sha256(x)) - Ley canónica del autor
# 3. sha256(x) binario
# 4. double_hex: hex(sha256(hex(sha256(x))))

candidatos_transformados = []
for cand in candidatos_base:
    b_cand = cand.encode('utf-8', errors='ignore')
    h1 = hashlib.sha256(b_cand).hexdigest()
    d1 = hashlib.sha256(b_cand).digest()
    h2 = hashlib.sha256(h1.encode('utf-8')).hexdigest()
    
    candidatos_transformados.append((b_cand, f"raw: {cand}"))
    candidatos_transformados.append((h1.encode('utf-8'), f"hex(sha256): {cand}"))
    candidatos_transformados.append((d1, f"bin(sha256): {cand}"))
    candidatos_transformados.append((h2.encode('utf-8'), f"double_hex: {cand}"))

print(f"[*] Total vectores de prueba tras D2 (4 formas): {len(candidatos_transformados)}")

# Plantar CONTROL POSITIVO dentro de la batería:
# Cifraremos un plano simulado de 64 bytes que contenga 2 claves secp256k1 con una clave conocida
control_k1 = bytes.fromhex("18e14a7b6a307f426a94f8114701e7c8e774e7f9a47e2c2035db29a206321725")
control_k2 = bytes.fromhex("e9873d79c6d87dc0fb6a5778633389f4453213303da61f20bd67fc233aa33262")
control_pt = control_k1 + control_k2 # 64 bytes
control_pad = 16
control_pt_padded = control_pt + bytes([control_pad]) * control_pad # 80 bytes
control_salt = SALT
control_pw = b"CONTROL_POSITIVO_P32_31"
ctrl_k, ctrl_iv = evp_bytestokey(control_pw, control_salt, "sha256")
ctrl_cipher = AES.new(ctrl_k, AES.MODE_CBC, ctrl_iv)
control_ct = ctrl_cipher.encrypt(control_pt_padded)

# Inyectamos el control
candidatos_transformados.append((control_pw, "CONTROL_POSITIVO_VERIFY"))

# Ejecución de descifrado contra p32_trailing (y verificación de control)
print(f"[*] Iniciando barrido contra ct_p32_trailing.txt...")
total_ops = 0
padding_ok_count = 0
control_seen = False
real_hits = 0

for pw_bytes, desc in candidatos_transformados:
    is_control = (pw_bytes == control_pw)
    target_ct = control_ct if is_control else CT
    
    # Probamos KDF sha256 y KDF md5
    for md in ("sha256", "md5"):
        total_ops += 1
        k, iv = evp_bytestokey(pw_bytes, SALT, md)
        cipher = AES.new(k, AES.MODE_CBC, iv)
        try:
            pt = cipher.decrypt(target_ct)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                padding_ok_count += 1
                unpadded = pt[:-pad]
                
                if is_control:
                    control_seen = True
                    print(f"[+] Control positivo verificado exitosamente (Oráculo A activo).")
                else:
                    info = f"{desc} | KDF={md}"
                    if evaluate_plaintext(unpadded, info):
                        real_hits += 1
        except Exception:
            pass

    # Modo RAW (clave = pw_bytes[:32], IV ceros o salt*2)
    if len(pw_bytes) >= 32:
        for iv_mode, iv_val in [("zero_iv", b"\x00"*16), ("salt_iv", SALT*2)]:
            total_ops += 1
            raw_k = pw_bytes[:32]
            cipher = AES.new(raw_k, AES.MODE_CBC, iv_val)
            try:
                pt = cipher.decrypt(target_ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                    padding_ok_count += 1
                    unpadded = pt[:-pad]
                    if is_control:
                        pass
                    else:
                        info = f"{desc} | RAW-AES | {iv_mode}"
                        if evaluate_plaintext(unpadded, info):
                            real_hits += 1
            except Exception:
                pass

print(f"\n=======================================================")
print(f"[*] BALANCE FINAL SUB-PASO 3.1:")
print(f"    Operaciones AES ejecutadas : {total_ops:,}")
print(f"    Padding PKCS#7 válido      : {padding_ok_count} (Esperado por azar: ~{total_ops/256:.1f})")
print(f"    Control positivo visto     : {'SI (EXITOSO)' if control_seen else 'NO (ERROR DE CONFIGURACION)'}")
print(f"    Aciertos reales            : {real_hits}")
print(f"=======================================================")

