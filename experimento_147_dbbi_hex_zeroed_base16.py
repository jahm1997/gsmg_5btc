#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 147: Desnudando dbbi — Flujo Hexadecimal Base-16 y Zeroing-Out de g, h, i
Verificación dual:
1. Clave privada directa de 32 bytes contra las wallets de Bitcoin (1GSMG... y 17ucy...).
2. Contraseña AES contra salph_inner, p32_trailing y ct_cosmic.txt (OpenSSL EVP sha256/md5 y shabef).
"""
import base64
import hashlib
from Crypto.Cipher import AES

def evp_openssl(passphrase: bytes, salt: bytes, md='sha256', key_len=32, iv_len=16):
    d = b''; d_i = b''
    while len(d) < (key_len + iv_len):
        h = hashlib.new(md)
        if d_i: h.update(d_i)
        h.update(passphrase); h.update(salt)
        d_i = h.digest(); d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

# Oráculos AES
targets = {}
for name, fname in [
    ('salph_inner', 'ct_salphaseion.txt'),
    ('p32_trailing', 'ct_p32_trailing.txt'),
    ('cosmic', 'ct_cosmic.txt')
]:
    with open(f'puzzles/gsmg_5btc/{fname}', 'rb') as f:
        raw = base64.b64decode(f.read().strip())
        targets[name] = (raw[8:16], raw[16:])

# Bitcoin secp256k1 check
import ecdsa

TARGET_ADDR_HALF = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
TARGET_ADDR_LUCY = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"
TARGET_HASH160_HALF = "a9553269572a317e39f0f518cb87c1a0ee1dbae4"
TARGET_HASH160_LUCY = "4bc4684534efd0c75467dbb69c4fae9999127bcf"

def check_bitcoin_key(priv_bytes: bytes, label: str):
    if len(priv_bytes) != 32:
        return
    try:
        sk = ecdsa.SigningKey.from_string(priv_bytes, curve=ecdsa.SECP256k1)
        vk = sk.verifying_key
        # Comprimido y no comprimido
        pub_uncomp = b'\x04' + vk.to_string()
        pub_comp = (b'\x02' if vk.to_string()[-1] % 2 == 0 else b'\x03') + vk.to_string()[:32]
        
        for p, is_c in [(pub_uncomp, False), (pub_comp, True)]:
            h160 = hashlib.new('ripemd160', hashlib.sha256(p).digest()).hexdigest()
            if h160 in (TARGET_HASH160_HALF, TARGET_HASH160_LUCY):
                print(f"\n🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥")
                print(f"¡¡¡BOOOOOOOOOOOM BITCOIN HIT TOTAL EN {label} ({'Comp' if is_c else 'Uncomp'})!!!")
                print(f"Hash160: {h160}")
                print(f"PrivKey Hex: {priv_bytes.hex()}")
                print(f"🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥🔥\n")
                return True
    except Exception:
        pass
    return False

dbbi = "dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe"

# 1. Regla B: Quitar 'ghi' -> 68 chars hex (34 bytes)
hex_b = ''.join(c for c in dbbi if c not in 'ghi')
bytes_b = bytes.fromhex(hex_b)

# 2. Regla A: 'ghi' -> '0' -> 91 chars -> 90 chars (45 bytes)
hex_a = ''.join('0' if c in 'ghi' else c for c in dbbi)
bytes_a = bytes.fromhex(hex_a[:90])

# Probar claves de 32 bytes contra Bitcoin
print("Verificando candidatos contra las wallets de Bitcoin de 5 BTC...")
check_bitcoin_key(bytes_b[:32], "hex_b[:32]")
check_bitcoin_key(bytes_b[2:34], "hex_b[2:34]")
check_bitcoin_key(bytes_a[:32], "hex_a[:32]")
check_bitcoin_key(bytes_a[13:45], "hex_a[13:45]")
check_bitcoin_key(hashlib.sha256(bytes_b).digest(), "sha256(bytes_b)")
check_bitcoin_key(hashlib.sha256(bytes_a).digest(), "sha256(bytes_a)")
check_bitcoin_key(hashlib.sha256(hex_b.encode()).digest(), "sha256(hex_b_str)")
check_bitcoin_key(hashlib.sha256(hex_a.encode()).digest(), "sha256(hex_a_str)")

# Construir candidatos para oráculos AES
candidates = set()

# A. Cadenas hex directas y sus hashes
for h_str in [hex_b, hex_b[:64], hex_a, hex_a[:64], hex_a[:90]]:
    candidates.add(h_str)
    candidates.add(h_str.upper())
    candidates.add(hashlib.sha256(h_str.encode()).hexdigest())
    candidates.add(hashlib.sha256(h_str.upper().encode()).hexdigest())

# B. Transformaciones de bytes (XOR 0x80, XOR 0x86, SUB 0x80, SUB 0x86)
for b_seq in [bytes_b, bytes_b[:32], bytes_a, bytes_a[:32]]:
    candidates.add(b_seq.hex())
    candidates.add(hashlib.sha256(b_seq).hexdigest())
    
    for mask in [0x80, 0x86, 0x88, 0x56]: # 0x56 = 86 decimal
        xor_b = bytes(b ^ mask for b in b_seq)
        candidates.add(xor_b.hex())
        candidates.add(hashlib.sha256(xor_b).hexdigest())
        try:
            s_asc = xor_b.decode('latin1')
            candidates.add(s_asc)
            candidates.add(hashlib.sha256(s_asc.encode()).hexdigest())
        except:
            pass

# C. Cruces con enter, thispassword y yinyang
for h_str in [hex_b[:64], bytes_b[:32].hex()]:
    for token in ["enter", "thispassword", "ciaobellao", "yinyang"]:
        candidates.add(f"{h_str}{token}")
        candidates.add(f"{token}{h_str}")
        candidates.add(hashlib.sha256(f"{h_str}{token}".encode()).hexdigest())

print(f"\nTotal candidatos evaluados en Exp 147: {len(candidates)}")

hits = 0
for cand in candidates:
    pw = cand.encode('utf-8', errors='ignore')
    for tname, (salt, ct) in targets.items():
        for md in ('sha256', 'md5'):
            try:
                k, iv = evp_openssl(pw, salt, md)
                cipher = AES.new(k, AES.MODE_CBC, iv)
                pt = cipher.decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
                    clean = pt[:-pad]
                    printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                    ratio = printable / len(clean) if clean else 0
                    if ratio >= 0.70 or len(clean) in (32, 64):
                        print(f"\n[★★★ ¡¡¡HIT CONFIRMADO EN {tname} ({md})!!! ★★★]")
                        print(f"Password: {cand[:80]}")
                        print(f"Plaintext ({len(clean)}B, ratio={ratio:.2f}): {clean[:100]}")
                        hits += 1
            except Exception:
                pass

print(f"Experimento 147 finalizado. Total hits: {hits}")

