import hashlib

tokens = [
    "matrixsumlist",
    "enter",
    "lastwordsbeforearchichoice",
    "thispassword",
    "matrixsumlist",
    "sha256",
    "theone"
]

print("=== CALCULANDO MASTER XOR KEY DE LOS 7 TOKENS ===")
hashes = [hashlib.sha256(t.encode('utf-8')).digest() for t in tokens]

# XOR acumulativo
master_xor = bytearray(hashes[0])
for h in hashes[1:]:
    for i in range(32):
        master_xor[i] ^= h[i]

key_hex = master_xor.hex()
print(f"Master XOR Key ({len(key_hex)} hex chars): {key_hex}")
print(f"Empieza por: {key_hex[:8]}")

