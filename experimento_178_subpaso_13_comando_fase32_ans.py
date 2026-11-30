#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 178: Sub-Paso 1.3 — El Comando Real de Desencriptación de Fase 3.2 y su Salida (ans)
contra ct_salphaseion.txt (salph_inner, 80B, salt 3ab585348552415d).

Enfoque:
- [A] 'yourlastcommand' = El comando ejecutado para abrir la Fase 3.2:
  * El comando de terminal OpenSSL completo o sus argumentos clave.
  * La preimagen de la Fase 3: 'jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple'.
  * La clave resultante: '250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c'.
- [B] 'anstoo' = La salida (ans) resultante devuelta por la Fase 3.2:
  * 'returntothesourcecodes'
  * 'reinsertingtheprimebasics'
  * 'twentythreecipherssixteenencryptionsandorsevenintertwinedpasswords'
  * 'hundredfourty' / '140'
  * 'ciaobellao'
  * 'incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive'
- Ensamble con operador shabef (SHA Before).
- Oráculo Multicapa con control positivo plantado.
"""

import os
import sys
import base64
import hashlib
import ecdsa
import base58
from Crypto.Cipher import AES

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
CT_FILE = os.path.join(BASE_DIR, "ct_salphaseion.txt")

TARGET_GSMG = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
TARGET_LUCY = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"
SECP256K1_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141

with open(CT_FILE, "r", encoding="utf-8") as f:
    b64_data = f.read().strip()
raw_blob = base64.b64decode(b64_data)
assert raw_blob[:8] == b"Salted__", "Cabecera OpenSSL no encontrada en salph_inner"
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
                print(f"[!] ¡¡¡VICTORIA TOTAL EN SALPH_INNER - CLAVES PRIVADAS ENCONTRADAS!!!")
                print(f"    Info: {source_info}")
                print(f"    k1 hex: {pt[:32].hex()}")
                print(f"    k2 hex: {pt[32:].hex()}")
                print(f"    Matches: {' | '.join(hit_msg)}")
                print(f"=======================================================\n")
                return True
            else:
                print(f"[+] Par SECP256k1 válido en salph_inner:")
                print(f"    k1={pt[:32].hex()} -> {addr1_c}")
                print(f"    k2={pt[32:].hex()} -> {addr2_c}")
                print(f"    Info: {source_info}")
                return True

    # Criterio B: Hex
    try:
        s_ascii = pt.decode('ascii')
        if len(s_ascii) in (64, 128) and all(c in "0123456789abcdefABCDEF" for c in s_ascii):
            print(f"\n[!] ¡HIT Criterio B (Hexadecimal en salph_inner)!: {s_ascii} (Info: {source_info})")
            return True
    except Exception:
        pass

    # Criterio C: WIF
    for prefix in (b"5", b"K", b"L"):
        if pt.startswith(prefix):
            try:
                base58.b58decode_check(pt)
                print(f"\n[!] ¡HIT Criterio C (WIF en salph_inner)!: {pt} (Info: {source_info})")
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
        print(f"\n[!] ¡HIT Criterio D (Texto legible en salph_inner)!: Ratio {ratio:.2f}, Racha {longest_run}")
        print(f"    Plaintext: {pt}")
        print(f"    Info: {source_info}")
        return True

    # Criterio E: Contenedor anidado
    if pt.startswith(b"Salted__") or pt.startswith(b"\x1f\x8b") or pt.startswith(b"PK\x03\x04"):
        print(f"\n[!] ¡HIT Criterio E (Contenedor anidado en salph_inner)!: {pt[:16].hex()} (Info: {source_info})")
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

# 1. Comandos de consola [A]
key_32 = "250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c"
preimage_32 = "jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"

cmd_list = [
    f"openssl enc -aes-256-cbc -d -a -A -md sha256 -in phase32.txt -pass pass:{key_32}",
    f"openssl enc -aes-256-cbc -d -in phase32.txt -pass pass:{key_32}",
    f"openssl enc -aes-256-cbc -d -a -A -md sha256 -in phase32.txt",
    f"pass:{key_32}",
    key_32,
    preimage_32,
    "jacquefresco",
    "giveitjustonesecond",
    "heisenbergsuncertaintyprinciple"
]

# 2. Respuestas de salida (ans) [B]
ans_list = [
    "ciaobellao",
    "ciaobella",
    "returntothesourcecodes",
    "reinsertingtheprimebasics",
    "twentythreecipherssixteenencryptionsandorsevenintertwinedpasswords",
    "hundredfourty",
    "140",
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "theprivatekeysbelongtohalfandbetterhalf",
    "halfandbetterhalf"
]

# Añadir candidatos sueltos y con sha256
for c in cmd_list:
    candidatos_base.add(c)
    candidatos_base.add(hashlib.sha256(c.encode('utf-8')).hexdigest())

for a in ans_list:
    candidatos_base.add(a)
    candidatos_base.add(hashlib.sha256(a.encode('utf-8')).hexdigest())

# Cruces shabef(A) y shabef(B)
for c in [key_32, preimage_32, "openssl enc -aes-256-cbc -d -a -A -md sha256 -in phase32.txt"]:
    sha_c = hashlib.sha256(c.encode('utf-8')).hexdigest()
    for a in ans_list:
        sha_a = hashlib.sha256(a.encode('utf-8')).hexdigest()
        
        # sha(cmd) + sha(ans)
        candidatos_base.add(f"{sha_c}{sha_a}")
        candidatos_base.add(f"{sha_c} {sha_a}")
        candidatos_base.add(f"{sha_a}{sha_c}")
        
        # cmd + sha(ans) y sha(cmd) + ans
        candidatos_base.add(f"{c}{sha_a}")
        candidatos_base.add(f"{sha_c}{a}")
        candidatos_base.add(f"{c}{a}")
        candidatos_base.add(f"{a}{c}")
        
        # sha(cmd + ans)
        candidatos_base.add(hashlib.sha256(f"{c}{a}".encode('utf-8')).hexdigest())

# Cruces con thispassword
for tp in ["thispassword", "this password"]:
    for a in ["ciaobellao", "halfandbetterhalf", "returntothesourcecodes"]:
        candidatos_base.add(f"{tp}{a}")
        candidatos_base.add(f"{tp}{key_32}")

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

# Control positivo plantado
control_k1 = bytes.fromhex("18e14a7b6a307f426a94f8114701e7c8e774e7f9a47e2c2035db29a206321725")
control_k2 = bytes.fromhex("e9873d79c6d87dc0fb6a5778633389f4453213303da61f20bd67fc233aa33262")
control_pt = control_k1 + control_k2
control_pad = 16
control_pt_padded = control_pt + bytes([control_pad]) * control_pad
control_pw = b"CONTROL_POSITIVO_SALPH_13"
ctrl_k, ctrl_iv = evp_bytestokey(control_pw, SALT, "sha256")
ctrl_cipher = AES.new(ctrl_k, AES.MODE_CBC, ctrl_iv)
control_ct = ctrl_cipher.encrypt(control_pt_padded)

candidatos_transformados.append((control_pw, "CONTROL_POSITIVO_VERIFY"))

print(f"[*] Total vectores de prueba tras D2: {len(candidatos_transformados)}")
print(f"[*] Iniciando barrido contra ct_salphaseion.txt (salph_inner)...")

total_ops = 0
padding_ok_count = 0
control_seen = False
real_hits = 0

for pw_bytes, desc in candidatos_transformados:
    is_control = (pw_bytes == control_pw)
    target_ct = control_ct if is_control else CT
    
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
print(f"[*] BALANCE FINAL SUB-PASO 1.3 (salph_inner):")
print(f"    Operaciones AES ejecutadas : {total_ops:,}")
print(f"    Padding PKCS#7 válido      : {padding_ok_count} (Esperado: ~{total_ops/256:.1f})")
print(f"    Control positivo visto     : {'SI (EXITOSO)' if control_seen else 'NO (ERROR)'}")
print(f"    Aciertos reales            : {real_hits}")
print(f"=======================================================")

