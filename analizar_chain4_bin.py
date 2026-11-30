import hashlib
import os

with open("puzzles/gsmg_5btc/cosmic_decrypted_1327.bin", "rb") as f:
    cc = f.read()

print(f"Longitud de cc: {len(cc)} bytes")
print(f"SHA-256 de cc: {hashlib.sha256(cc).hexdigest()}")

# 1. Extraer cc[158:][:1168]
cc_slice = cc[158:][:1168]
print(f"\nSlice cc[158:][:1168] len: {len(cc_slice)} bytes")
sha_slice = hashlib.sha256(cc_slice).hexdigest()
print(f"SHA-256 slice raw: {sha_slice}")
print(f"¿Coincide con chain4.bin de Issue #84 (a80a399af1221bd62538594141bee1064e1b071b547d60729f13c0224041a0f7)? {sha_slice == 'a80a399af1221bd62538594141bee1064e1b071b547d60729f13c0224041a0f7'}")

# Guardar chain4.bin
with open("puzzles/gsmg_5btc/chain4.bin", "wb") as f:
    f.write(cc_slice)
print("Guardado en puzzles/gsmg_5btc/chain4.bin")

# 2. Analizar estructura de chain4 (48 bytes header + 35 bloques de 32 bytes = 1168 bytes)
header = cc_slice[:48]
blocks = [cc_slice[48 + i*32 : 48 + (i+1)*32] for i in range(35)]

print(f"\nHeader (48 bytes) hex: {header.hex()}")
print(f"Header repr: {repr(header)}")
print(f"Total bloques: {len(blocks)} (cada uno de 32 bytes: {all(len(b)==32 for b in blocks)})")
print(f"Bloque 0: {blocks[0].hex()}")
print(f"Bloque 1: {blocks[1].hex()}")
print(f"Bloque 34 (ultimo): {blocks[34].hex()}")

# 3. Aplicar XOR mask b657264f2f6e6921 segun Issue #108
mask = bytes.fromhex("b657264f2f6e6921")
xored = bytes(b ^ mask[i % len(mask)] for i, b in enumerate(cc_slice))
print(f"\nXORed slice len: {len(xored)}, SHA-256: {hashlib.sha256(xored).hexdigest()}")
print(f"XORed header snippet: {repr(xored[:48])}")

