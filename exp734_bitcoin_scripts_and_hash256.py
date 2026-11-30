"""
EXPERIMENTO 734: Verificación Integral de Hipótesis Bitcoin Scripts, hash256 y Criptoanálisis Estructural
Metodología: /strict-compliance con Control Positivo Obligatorio (Fase 2 y Fase 3.2).

Objetivo:
1. Eliminar el filtro ciego de texto ASCII (printable_ratio >= 0.70).
2. Inspeccionar descifrados para:
   - Relleno PKCS#7 matemáticamente válido (especialmente 16 bytes de 0x10 -> payload de 64B).
   - Dos claves privadas de 32 bytes (k1, k2) que deriven la clave pública del premio:
     P = 04f4d1bbd91e65e2a019566a17574e97dae908b784b388891848007e4f55d5a4649c73d25fc5ed8fd7227cab0be4e576c0c6404db5aa546286563e4be12bf33559
   - Opcodes estándar de Bitcoin Script (0x76, 0xa9, 0x14, 0x88, 0xac, 0x52, 0x21, 0xae, 0xaa, 0x20, 0x87).
   - Formatos WIF y direcciones Bitcoin.
3. Probar las variantes de KDF:
   - SHA-256 estándar (openssl evp_bytestokey -md sha256).
   - Double SHA-256 (hash256 = sha256(sha256(x))).
   - KDF con aanstoot, Romans 9:33 y firsthint/lastcommand.
"""

import os
import sys
import hashlib
import base64
from Cryptodome.Cipher import AES

# 1. CONTROLES POSITIVOS Y ENGINE
def evp_bytestokey(passphrase: bytes, salt: bytes, key_len=32, iv_len=16, md=hashlib.sha256):
    d = b""
    d_i = b""
    while len(d) < (key_len + iv_len):
        d_i = md(d_i + passphrase + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

def hash256(b: bytes) -> bytes:
    return hashlib.sha256(hashlib.sha256(b).digest()).digest()

def evp_bytestokey_hash256(passphrase: bytes, salt: bytes, key_len=32, iv_len=16):
    d = b""
    d_i = b""
    while len(d) < (key_len + iv_len):
        d_i = hash256(d_i + passphrase + salt)
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

def decrypt_openssl_aes(raw_ct_with_salt: bytes, passphrase: bytes, use_hash256=False):
    if not raw_ct_with_salt.startswith(b"Salted__"):
        return None, "no_salted_header"
    salt = raw_ct_with_salt[8:16]
    ct = raw_ct_with_salt[16:]
    
    if use_hash256:
        key, iv = evp_bytestokey_hash256(passphrase, salt)
    else:
        key, iv = evp_bytestokey(passphrase, salt, md=hashlib.sha256)
        
    cipher = AES.new(key, AES.MODE_CBC, iv)
    pt = cipher.decrypt(ct)
    
    # Check PKCS7 padding
    pad_len = pt[-1]
    if 1 <= pad_len <= 16:
        if pt[-pad_len:] == bytes([pad_len]) * pad_len:
            return pt[:-pad_len], f"valid_pkcs7_pad_{pad_len}"
            
    return pt, "invalid_pad"

# 2. VALIDAR CONTROLES POSITIVOS
print("=== VERIFICANDO CONTROLES POSITIVOS ===")
# Fase 2 usa sha256_hex("causality") como contraseña
key_p2 = hashlib.sha256(b"causality").hexdigest().encode('ascii')
with open('./ct_phase2.txt', 'r') as f:
    ct_p2_b64 = f.read().strip()
pt_p2, status_p2 = decrypt_openssl_aes(base64.b64decode(ct_p2_b64), key_p2)
assert status_p2.startswith("valid_pkcs7"), f"Fase 2 fallo: {status_p2}"
assert len(pt_p2) == 648, f"Fase 2 len esperado 648, obtenido {len(pt_p2)}"
print(f"Control Positivo Fase 2: PASS (648 bytes, pad={status_p2})")

# Clave Fase 3.2
key_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode('ascii')
with open('./ct_phase32.txt', 'r') as f:
    ct_p32_b64 = f.read().strip()
pt_p32, status_p32 = decrypt_openssl_aes(base64.b64decode(ct_p32_b64), key_p32)
assert status_p32.startswith("valid_pkcs7"), f"Fase 3.2 fallo: {status_p32}"
assert len(pt_p32) == 2422, f"Fase 3.2 len esperado 2422, obtenido {len(pt_p32)}"
print(f"Control Positivo Fase 3.2: PASS (2422 bytes, pad={status_p32})")
print("Controles Positivos: 2/2 PASS\n")

# 3. CARGAR OBJETIVOS CRIPTOGRÁFICOS
with open('./ct_salphaseion.txt', 'r') as f:
    ct_salph_raw = base64.b64decode(f.read().strip())

with open('./ct_p32_trailing.txt', 'r') as f:
    ct_p32t_raw = base64.b64decode(f.read().strip())

# Prize addresses hashes
HASH160_HALF = bytes.fromhex("a9553269572a317e39f0f518cb87c1a0ee1dbae4")
HASH160_LUCY = bytes.fromhex("4bc468447fe1b048ad030a2f9a125478eabc4ed6")

import ecdsa
SECP_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141

def pubkey_to_hash160(pub_bytes: bytes) -> bytes:
    s = hashlib.sha256(pub_bytes).digest()
    r = hashlib.new('ripemd160')
    r.update(s)
    return r.digest()

def check_secp256k1_privkey(k_bytes: bytes):
    if len(k_bytes) != 32:
        return False, None
    scalar = int.from_bytes(k_bytes, 'big')
    if not (1 <= scalar < SECP_N):
        return False, None
    try:
        sk = ecdsa.SigningKey.from_secret_exponent(scalar, curve=ecdsa.SECP256k1)
        vk = sk.verifying_key
        pub_uncomp = b'\x04' + vk.to_string()
        if pubkey_to_hash160(pub_uncomp) == HASH160_HALF:
            return True, "HALF (1GSMG1JC...)"
        if pubkey_to_hash160(pub_uncomp) == HASH160_LUCY:
            return True, "LUCY (17ucy1K9...)"
            
        x = vk.pubkey.point.x()
        y = vk.pubkey.point.y()
        prefix = b'\x02' if (y % 2 == 0) else b'\x03'
        pub_comp = prefix + x.to_bytes(32, 'big')
        h_comp = pubkey_to_hash160(pub_comp)
        if h_comp == HASH160_HALF:
            return True, "HALF (1GSMG1JC...)"
        if h_comp == HASH160_LUCY:
            return True, "LUCY (17ucy1K9...)"
    except Exception:
        pass
    return False, None

def evaluate_payload(pt, label, target_name):
    # Check 1: 64-byte payload (two 32-byte keys)
    if len(pt) == 64:
        k1 = pt[:32]
        k2 = pt[32:]
        hit1, w1 = check_secp256k1_privkey(k1)
        hit2, w2 = check_secp256k1_privkey(k2)
        if hit1 or hit2:
            print(f"!!! HIT SECP256K1 EN 64B PAYLOAD en {target_name} ({w1 or w2}) con {label} !!!")
            return True
        # Check sum k1 + k2
        s1 = int.from_bytes(k1, 'big')
        s2 = int.from_bytes(k2, 'big')
        if 0 < s1 < SECP_N and 0 < s2 < SECP_N:
            k_sum = ((s1 + s2) % SECP_N).to_bytes(32, 'big')
            hit_sum, w_sum = check_secp256k1_privkey(k_sum)
            if hit_sum:
                print(f"!!! HIT SECP256K1 SUMA EN 64B ({w_sum}) en {target_name} con {label} !!!")
                return True

    # Check 2: 32-byte window for private key
    if len(pt) >= 32:
        for offset in range(len(pt) - 31):
            hit, w = check_secp256k1_privkey(pt[offset:offset+32])
            if hit:
                print(f"!!! HIT SECP256K1 WINDOW en {target_name} ({w}) offset={offset} con {label} !!!")
                return True

    # Check 3: Bitcoin Script opcodes
    if len(pt) >= 3:
        if pt[:2] == b"\x76\xa9":
            print(f"!!! HIT BITCOIN SCRIPT P2PKH en {target_name} con {label}: {pt.hex()} !!!")
            return True
        if pt[:2] == b"\x52\x21":
            print(f"!!! HIT BITCOIN SCRIPT 2-OF-2 MULTISIG en {target_name} con {label}: {pt.hex()} !!!")
            return True
        if pt[:2] in (b"\xa9\x14", b"\xaa\x20"):
            print(f"!!! HIT BITCOIN SCRIPT P2SH / P2SH32 en {target_name} con {label}: {pt.hex()} !!!")
            return True

    # Check 4: Text / WIF / Hex / English
    printable = sum(1 for c in pt if 32 <= c <= 126 or c in (10, 13))
    ratio = printable / len(pt) if pt else 0
    if ratio >= 0.70:
        print(f"!!! HIT TEXTO ASCII (ratio={ratio:.2f}) en {target_name} con {label}: {pt[:80]} !!!")
        return True
        
    return False

# 4. CONSTRUCCIÓN DE CANDIDATOS
candidatos_base = [
    # Soup tokens
    b"ourfirsthintisyourlastcommand",
    b"fourfirsthintisyourlastcommand",
    b"matrixsumlist",
    b"enter",
    b"lastwordsbeforearchichoice",
    b"thispassword",
    b"theflowerblossomsthroughwhatseemstobeaconcretesurface",
    b"theseedisplanted",
    b"causality",
    b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple",
    b"returntothesourcecodes",
    b"returntothesourcecodesallowingatemporarydisseminationofthegridyoucarryreinsertingtheprimebasics",
    
    # Theological & Dutch Aanstoot (Rom 9:33)
    b"aanstoot",
    b"steendesaanstoots",
    b"steendesaanstootsenrotsderergernis",
    b"stumblingblock",
    b"salvation",
    b"salphaseion",
    b"salphation",
    b"sion",
    b"halfandbetterhalf",
    b"theprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    
    # 2020 Poem lines
    b"rosesarewhitebutoftenred",
    b"yellowhasanumberandsodoesblue",
    b"gobacktothefirstpuzzlepiecewithoutfurtherado",
    b"itmighthaveshownyouonlyonedoor",
    b"bewarethattherabbitsnestmaycontainawholelotmore",
    b"hushhush",
    b"withoutfurtherado",
    b"rabbitsnest",
    
    # Combinations & variations
    b"ourfirsthintisyourlastcommand\n",
    b"fourfirsthintisyourlastcommand\n",
    b"thispassword\n",
    b"enter\n",
    b"thispasswordenter",
    b"enterthispassword",
    b"matrixsumlistenter",
    b"yellowblueprimes",
    b"yinyang",
]

lista_candidatos = []
for c in candidatos_base:
    # 1. Literal
    lista_candidatos.append((f"literal_{c.decode('latin1', 'ignore')[:25]}", c))
    # 2. SHA256 hex
    h_hex = hashlib.sha256(c).hexdigest().encode('ascii')
    lista_candidatos.append((f"sha256_hex_{c.decode('latin1', 'ignore')[:20]}", h_hex))
    # 3. SHA256 raw bytes
    h_raw = hashlib.sha256(c).digest()
    lista_candidatos.append((f"sha256_raw_{c.decode('latin1', 'ignore')[:20]}", h_raw))
    # 4. Hash256 hex (Double SHA256)
    h2_hex = hash256(c).hex().encode('ascii')
    lista_candidatos.append((f"hash256_hex_{c.decode('latin1', 'ignore')[:20]}", h2_hex))
    # 5. Hash256 raw bytes
    h2_raw = hash256(c)
    lista_candidatos.append((f"hash256_raw_{c.decode('latin1', 'ignore')[:20]}", h2_raw))

print(f"Total candidatos compilados: {len(lista_candidatos)}")

# 5. EJECUTAR PRUEBAS
print("\n=== EJECUTANDO EVALUADOR BITCOIN / SCRIPT EN SALPH_INNER Y P32_TRAILING ===")
hits_total = 0
tests_run = 0

for target_name, ct_raw in [("salph_inner", ct_salph_raw), ("p32_trailing", ct_p32t_raw)]:
    for desc, cand in lista_candidatos:
        for use_h256 in [False, True]:
            kdf_mode = "hash256_kdf" if use_h256 else "sha256_kdf"
            full_label = f"{desc} | {kdf_mode}"
            tests_run += 1
            
            pt, status = decrypt_openssl_aes(ct_raw, cand, use_hash256=use_h256)
            
            if status.startswith("valid_pkcs7"):
                pad_num = int(status.split("_")[-1])
                # Report padding >= 4
                if pad_num >= 4:
                    print(f"[PAD ANÓMALO {pad_num}] {target_name} con {full_label} -> len={len(pt)}")
                if evaluate_payload(pt, full_label, target_name):
                    hits_total += 1

print(f"\nPruebas finalizadas: {tests_run} ejecuciones.")
print(f"Hits de payload Bitcoin / Script / Claves / Texto: {hits_total}")
