#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AUDITORÍA DE CHECKSUM DE BITCOIN Y SECP256K1 EN DBBI (36 BYTES EN BASE-9)
========================================================================
Hipótesis: dbbi (91 chars en Base-9) representa un BigInt de 36 bytes (288 bits):
32 bytes de clave privada secp256k1 + 4 bytes de checksum double-SHA256.

9! = 362,880 permutaciones evaluadas con pesos posicionales precomputados.
Verifica:
1. Checksum estándar de Bitcoin: sha256(sha256(b[:32]))[:4] == b[32:36]
2. Checksum inverso: sha256(sha256(b[4:36]))[:4] == b[:4]
3. Multiplicación de clave privada secp256k1 para las direcciones objetivo:
   - 1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe
   - 17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa
"""

import json
import itertools
import hashlib
import time

# 1. Cargar dbbi
dbbi = 'dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe'
L = len(dbbi)
symbols = 'abcdefghi'

# Precomputar pesos posicionales en base 9: W[c] = sum(9**(L - 1 - k) for k where dbbi[k] == c)
weights = {}
for c in symbols:
    indices = [k for k, ch in enumerate(dbbi) if ch == c]
    weights[c] = sum(9**(L - 1 - k) for k in indices)

print(f"Pesos posicionales calculados para {len(symbols)} símbolos en Base-9.")

# Direcciones objetivo en HASH160 (ripemd160(sha256(pubkey)))
TARGET_GSMG = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
TARGET_LUCY = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"

# Decodificar Base58Check a hash160
B58_CHARS = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
def b58_to_h160(addr):
    n = 0
    for c in addr:
        n = n * 58 + B58_CHARS.index(c)
    h = n.to_bytes(25, 'big')
    return h[1:21]

h160_gsmg = b58_to_h160(TARGET_GSMG)
h160_lucy = b58_to_h160(TARGET_LUCY)
print(f"Target GSMG hash160: {h160_gsmg.hex()}")
print(f"Target Lucy hash160: {h160_lucy.hex()}")

# Precomputar secp256k1 si coincurve / ecdsa está disponible
has_ecc = False
try:
    from coincurve import PrivateKey
    has_ecc = True
    print("Módulo ECC disponible: coincurve")
except:
    try:
        import ecdsa
        has_ecc = True
        print("Módulo ECC disponible: ecdsa")
    except:
        print("Módulo ECC no disponible, usando solo checksum y hashes")

def pub_to_h160(pub_bytes):
    s = hashlib.sha256(pub_bytes).digest()
    r = hashlib.new('ripemd160', s).digest()
    return r

# Evaluador de permutaciones
t0 = time.time()
checksum_hits = 0
ecc_hits = 0

print("\nIniciando escaneo de 362,880 permutaciones de Base-9...")

for count, perm in enumerate(itertools.permutations(range(9))):
    # perm maps 'a'->perm[0], 'b'->perm[1], ..., 'i'->perm[8]
    val = sum(perm[i] * weights[c] for i, c in enumerate(symbols))
    
    # Probar big-endian y little-endian
    for endian in ['big', 'little']:
        try:
            b = val.to_bytes(36, endian)
        except OverflowError:
            continue
            
        # 1. Verificar Bitcoin double-SHA256 checksum (32 bytes key + 4 bytes checksum)
        key32 = b[:32]
        cs4 = b[32:36]
        expected_cs = hashlib.sha256(hashlib.sha256(key32).digest()).digest()[:4]
        if cs4 == expected_cs:
            checksum_hits += 1
            print(f"\n🎯 [CHECKSUM HIT BIG] Perm: {perm} | Endian: {endian} | Key32: {key32.hex()} | CS: {cs4.hex()}")
            
        # 2. Verificar formato inverso (4 bytes checksum + 32 bytes key)
        key32_inv = b[4:36]
        cs4_inv = b[:4]
        expected_cs_inv = hashlib.sha256(hashlib.sha256(key32_inv).digest()).digest()[:4]
        if cs4_inv == expected_cs_inv:
            checksum_hits += 1
            print(f"\n🎯 [CHECKSUM HIT INV] Perm: {perm} | Endian: {endian} | Key32: {key32_inv.hex()} | CS: {cs4_inv.hex()}")
            
        # 3. Si hay ECC, verificar directamente contra las direcciones objetivo
        if has_ecc:
            # Probar key32
            priv_int = int.from_bytes(key32, 'big')
            if 0 < priv_int < 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141:
                try:
                    pk = PrivateKey(key32)
                    # Comprimida
                    h160_c = pub_to_h160(pk.public_key.format(compressed=True))
                    # No comprimida
                    h160_u = pub_to_h160(pk.public_key.format(compressed=False))
                    if h160_c in (h160_gsmg, h160_lucy) or h160_u in (h160_gsmg, h160_lucy):
                        ecc_hits += 1
                        print(f"\n🔥🔥🔥 [SECP256K1 KEY MATCH!] Perm: {perm} | Endian: {endian} | Key: {key32.hex()} 🔥🔥🔥")
                except: pass

    if count > 0 and count % 100000 == 0:
        elapsed = time.time() - t0
        rate = count / elapsed
        print(f"Progreso: {count}/362,880 ({count/362880*100:.1f}%) | Velocidad: {rate:.0f} perms/sec | Elapsed: {elapsed:.1f}s")

elapsed = time.time() - t0
print(f"\nEscaneo completado en {elapsed:.2f}s ({362880/elapsed:.0f} perms/sec).")
print(f"Total Checksum Hits: {checksum_hits} | Total ECC Hits: {ecc_hits}")

