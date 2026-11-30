#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 174: Sub-Paso 3.2 — Puente Decentraland / SalPhaseIon contra ct_p32_trailing.txt
Enfoque: Probar si el material generado por el bypass de Decentraland (febrero 2020)
era la llave original del candado cerrado al final de la Fase 3.2.

Elementos a probar:
1. La instrucción de audio: HASHTHETEXT (y variantes).
2. La URL / hash de SalPhaseIon: 89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32.
3. El texto visible original del Día 1 / imagen Génesis (todas las combinaciones de líneas con/sin dirección BTC).
4. Coordenadas y nombres de Decentraland: "-41,-17", "puzzlepiece", "salphaseion".
5. Cruces canónicos con la clave de Fase 3.2 (250f3772...) y M91.
6. Oráculo Multicapa (SECP256k1, WIF, Texto, Hex, Anidado) con control positivo plantado.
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
    # Criterio A: 64 bytes exactos (2 claves SECP256k1)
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
                print(f"[+] Par SECP256k1 válido encontrado (no vanity directa):")
                print(f"    k1={pt[:32].hex()} -> {addr1_c}")
                print(f"    k2={pt[32:].hex()} -> {addr2_c}")
                print(f"    Info: {source_info}")
                return True

    # Criterio B: Hex
    try:
        s_ascii = pt.decode('ascii')
        if len(s_ascii) in (64, 128) and all(c in "0123456789abcdefABCDEF" for c in s_ascii):
            print(f"\n[!] ¡HIT Criterio B (Hexadecimal)!: {s_ascii} (Info: {source_info})")
            return True
    except Exception:
        pass

    # Criterio C: WIF
    for prefix in (b"5", b"K", b"L"):
        if pt.startswith(prefix):
            try:
                base58.b58decode_check(pt)
                print(f"\n[!] ¡HIT Criterio C (WIF)!: {pt} (Info: {source_info})")
                return True
            except Exception:
                pass

    # Criterio D: Imprimible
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
        print(f"\n[!] ¡HIT Criterio D (Texto legible)!: Ratio {ratio:.2f}, Racha {longest_run}")
        print(f"    Plaintext: {pt}")
        print(f"    Info: {source_info}")
        return True

    # Criterio E: Contenedor anidado
    if pt.startswith(b"Salted__") or pt.startswith(b"\x1f\x8b") or pt.startswith(b"PK\x03\x04"):
        print(f"\n[!] ¡HIT Criterio E (Contenedor anidado)!: {pt[:16].hex()} (Info: {source_info})")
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

candidatos_base = set()

# 1. HASHTHETEXT y variaciones
h_variants = [
    "HASHTHETEXT", "hashthetext", "HashTheText", "HASH THE TEXT", "hash the text",
    "hashthetextontheimage", "hash the text on the image", "HASHTHETEXTONTHEIMAGE"
]
for h in h_variants:
    candidatos_base.add(h)

# 2. La URL y hash de SalPhaseIon
url_hash = "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32"
candidatos_base.add(url_hash)
candidatos_base.add(url_hash.upper())
candidatos_base.add(f"gsmg.io/{url_hash}")
candidatos_base.add(f"https://gsmg.io/{url_hash}")
candidatos_base.add("salphaseion")
candidatos_base.add("SalPhaseIon")
candidatos_base.add("SALPHASEION")

# 3. Datos de Decentraland
decentraland_items = [
    "decentraland", "Decentraland", "-41,-17", "-41, -17", "(-41,-17)", "(-41, -17)",
    "puzzlepiece", "puzzlepiece.mp3", "puzzlepiece.wav", "puzzlepiece.ogg",
    "phaseinversion", "phase inversion", "phase_inversion", "stereo", "invertphase"
]
for d in decentraland_items:
    candidatos_base.add(d)

# 4. Texto impreso en la imagen Génesis (Día 1)
# El texto exacto de la imagen que da el hash de SalPhaseIon:
genesis_lines = [
    "GSMG.IO",
    "5 BTC PUZZLE CHALLENGE",
    "THE WINNER WILL RECEIVE 5 BTC TO THIS ADDRESS:",
    TARGET_GSMG,
    "GOOD LUCK!",
    "FOLLOW THE WHITE RABBIT"
]

# Variantes de concatenación del texto Génesis
candidatos_base.add("".join(genesis_lines))
candidatos_base.add("\n".join(genesis_lines))
candidatos_base.add("\r\n".join(genesis_lines))
candidatos_base.add(" ".join(genesis_lines))

# Solo con la dirección
candidatos_base.add(TARGET_GSMG)
candidatos_base.add(f"1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe")

# 5. Cruces canónicos:
# Clave 3.2 (250f3772...) cruzada con SalPhaseIon y HASHTHETEXT
key_32 = "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c"
for h in ["HASHTHETEXT", "hashthetext", url_hash, "salphaseion"]:
    candidatos_base.add(f"{key_32}{h}")
    candidatos_base.add(f"{h}{key_32}")
    candidatos_base.add(f"{key_32}_{h}")

# Cruces de HASHTHETEXT con M91 y Architect
for m in ["ciaobellao", "halfandbetterhalf", "thematrixhasyou", "why"]:
    candidatos_base.add(f"hashthetext{m}")
    candidatos_base.add(f"HASHTHETEXT{m}")
    candidatos_base.add(f"{m}hashthetext")

print(f"[*] Total candidatos base generados: {len(candidatos_base)}")

# Multiplicación de formas de transformación (D2)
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

# Control positivo plantado
control_k1 = bytes.fromhex("18e14a7b6a307f426a94f8114701e7c8e774e7f9a47e2c2035db29a206321725")
control_k2 = bytes.fromhex("e9873d79c6d87dc0fb6a5778633389f4453213303da61f20bd67fc233aa33262")
control_pt = control_k1 + control_k2
control_pad = 16
control_pt_padded = control_pt + bytes([control_pad]) * control_pad
control_pw = b"CONTROL_POSITIVO_P32_32"
ctrl_k, ctrl_iv = evp_bytestokey(control_pw, SALT, "sha256")
ctrl_cipher = AES.new(ctrl_k, AES.MODE_CBC, ctrl_iv)
control_ct = ctrl_cipher.encrypt(control_pt_padded)

candidatos_transformados.append((control_pw, "CONTROL_POSITIVO_VERIFY"))

print(f"[*] Total vectores de prueba tras D2: {len(candidatos_transformados)}")
print(f"[*] Iniciando barrido contra ct_p32_trailing.txt...")

total_ops = 0
padding_ok_count = 0
control_seen = False
real_hits = 0

for pw_bytes, desc in candidatos_transformados:
    is_control = (pw_bytes == control_pw)
    target_ct = control_ct if is_control else CT
    
    # KDF sha256 y md5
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
                    print(f"[+] Control positivo verificado exitosamente.")
                else:
                    info = f"{desc} | KDF={md}"
                    if evaluate_plaintext(unpadded, info):
                        real_hits += 1
        except Exception:
            pass

    # Modo RAW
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
                    if not is_control:
                        info = f"{desc} | RAW | {iv_mode}"
                        if evaluate_plaintext(unpadded, info):
                            real_hits += 1
            except Exception:
                pass

print(f"\n=======================================================")
print(f"[*] BALANCE FINAL SUB-PASO 3.2:")
print(f"    Operaciones AES ejecutadas : {total_ops:,}")
print(f"    Padding PKCS#7 válido      : {padding_ok_count} (Esperado: ~{total_ops/256:.1f})")
print(f"    Control positivo visto     : {'SI (EXITOSO)' if control_seen else 'NO (ERROR)'}")
print(f"    Aciertos reales            : {real_hits}")
print(f"=======================================================")

