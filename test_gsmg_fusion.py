#!/usr/bin/env python3
"""
Laboratorio de Combinación Criptográfica sobre secp256k1:
THE_HALF + THE_BETTER_HALF + TRAIL -> 1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe
"""

import hashlib
import hmac
import ecdsa
import base58

TARGET_ADDR = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"

k1_hex = "0423d9115a1dc756d5d08d2de880ab508bd4745fc97709f4fcb513f2cb8fcc35"
k2_hex = "48cc46e66bdd36b09ae344552f606a761f9d90681f20dfefe2b43db18b623971"
trail_hex = "fc0c1b02"

k1_bytes = bytes.fromhex(k1_hex)
k2_bytes = bytes.fromhex(k2_hex)
trail_bytes = bytes.fromhex(trail_hex)

k1 = int(k1_hex, 16)
k2 = int(k2_hex, 16)
trail = int(trail_hex, 16)

n = ecdsa.SECP256k1.order
G = ecdsa.SECP256k1.generator

def b58c(b):
    h = hashlib.sha256(hashlib.sha256(b).digest()).digest()[:4]
    return base58.b58encode(b + h).decode()

def priv_to_addr(k_val, comp=True):
    if not (1 <= k_val < n):
        return None
    P = k_val * G
    if comp:
        pk = bytes([2 if P.y() % 2 == 0 else 3]) + P.x().to_bytes(32, 'big')
    else:
        pk = b'\x04' + P.x().to_bytes(32, 'big') + P.y().to_bytes(32, 'big')
    h160 = hashlib.new('ripemd160', hashlib.sha256(pk).digest()).digest()
    return b58c(b'\x00' + h160)

def test_key(k_val, name):
    if not (1 <= k_val < n):
        return False
    a_c = priv_to_addr(k_val, True)
    a_u = priv_to_addr(k_val, False)
    if a_c == TARGET_ADDR or a_u == TARGET_ADDR:
        print("\n" + "!" * 80)
        print(f"¡¡¡ÉXITO TOTAL: CLAVE DE 1GSMG1JC... ENCONTRADA!!!")
        print(f"Operación: {name}")
        print(f"Clave Privada (hex): {k_val.to_bytes(32, 'big').hex()}")
        print(f"Dirección Comprimida: {a_c}")
        print(f"Dirección Descomprimida: {a_u}")
        print("!" * 80 + "\n")
        return True
    return False

print("Iniciando batería de combinaciones matemáticas...")

# 1. Operaciones directas de Curva Elíptica mod n
ops_mod_n = [
    ("k1 + k2", (k1 + k2) % n),
    ("k2 - k1", (k2 - k1) % n),
    ("k1 - k2", (k1 - k2) % n),
    ("k1 * k2", (k1 * k2) % n),
    ("k1 * inv(k2)", (k1 * pow(k2, n - 2, n)) % n),
    ("k2 * inv(k1)", (k2 * pow(k1, n - 2, n)) % n),
    ("k1 ^ k2 (XOR)", k1 ^ k2),
]

for name, val in ops_mod_n:
    if test_key(val, name): exit(0)
    # Variaciones con TRAIL
    if test_key((val + trail) % n, f"{name} + trail"): exit(0)
    if test_key((val - trail) % n, f"{name} - trail"): exit(0)
    if test_key((val * trail) % n, f"{name} * trail"): exit(0)
    if test_key((val ^ trail), f"{name} ^ trail"): exit(0)

# 2. Concat & Hashes
concat_variants = [
    ("k1 + k2", k1_bytes + k2_bytes),
    ("k2 + k1", k2_bytes + k1_bytes),
    ("k1 + k2 + trail", k1_bytes + k2_bytes + trail_bytes),
    ("k2 + k1 + trail", k2_bytes + k1_bytes + trail_bytes),
    ("trail + k1 + k2", trail_bytes + k1_bytes + k2_bytes),
    ("trail + k2 + k1", trail_bytes + k2_bytes + k1_bytes),
    ("k1 + trail + k2", k1_bytes + trail_bytes + k2_bytes),
    ("k2 + trail + k1", k2_bytes + trail_bytes + k1_bytes),
]

for name, b_data in concat_variants:
    # SHA-256
    h_sha = hashlib.sha256(b_data).digest()
    if test_key(int.from_bytes(h_sha, 'big'), f"SHA256({name})"): exit(0)
    # Double SHA-256
    h_dsha = hashlib.sha256(h_sha).digest()
    if test_key(int.from_bytes(h_dsha, 'big'), f"Double_SHA256({name})"): exit(0)
    # RIPEMD160 / SHA512
    h_512 = hashlib.sha512(b_data).digest()
    if test_key(int.from_bytes(h_512[:32], 'big'), f"SHA512_first32({name})"): exit(0)
    if test_key(int.from_bytes(h_512[32:], 'big'), f"SHA512_last32({name})"): exit(0)
    # HMAC
    h_hmac1 = hmac.new(k1_bytes, k2_bytes + trail_bytes, hashlib.sha256).digest()
    if test_key(int.from_bytes(h_hmac1, 'big'), f"HMAC(k1, k2+trail)"): exit(0)
    h_hmac2 = hmac.new(k2_bytes, k1_bytes + trail_bytes, hashlib.sha256).digest()
    if test_key(int.from_bytes(h_hmac2, 'big'), f"HMAC(k2, k1+trail)"): exit(0)

# 3. BIP32 Derivaciones
for name, seed_bytes in concat_variants:
    I = hmac.new(b"Bitcoin seed", seed_bytes, hashlib.sha512).digest()
    k_master = int.from_bytes(I[:32], 'big')
    if test_key(k_master, f"BIP32_Master({name})"): exit(0)
    # Probar hijos m/0 y m/0/0
    c_master = I[32:]
    for child_idx in [0, 1, 0x80000000]:
        I_child = hmac.new(c_master, b'\x00' + I[:32] + child_idx.to_bytes(4, 'big'), hashlib.sha512).digest()
        k_child = (int.from_bytes(I_child[:32], 'big') + k_master) % n
        if test_key(k_child, f"BIP32_Child_{child_idx}({name})"): exit(0)

print("Batería directa completada sin match directo.")

