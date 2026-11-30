import hashlib

with open("puzzles/gsmg_5btc/cosmic_decrypted_1327.bin", "rb") as f:
    cc = f.read()

assert len(cc) == 1327, f"Esperado 1327B, obtenido {len(cc)}"

# 1. Bitstream row-major
bits = []
for b in cc:
    for i in range(7, -1, -1):
        bits.append((b >> i) & 1)

total_bits = 103 * 103
matrix_bits = bits[:total_bits]
padding_bits = bits[total_bits:]
print(f"Total bits: {len(bits)}, matrix bits: {len(matrix_bits)}, padding bits: {len(padding_bits)}")
print(f"Padding bits value: {padding_bits}")

matrix = [matrix_bits[i * 103 : (i + 1) * 103] for i in range(103)]
row_sums = [sum(row) for row in matrix]
col_sums = [sum(matrix[r][c] for r in range(103)) for c in range(103)]

print(f"Row sums min={min(row_sums)}, max={max(row_sums)}, sum={sum(row_sums)}")
print(f"Col sums min={min(col_sums)}, max={max(col_sums)}, sum={sum(col_sums)}")

# Verificar shift = 7
secondary_chars = []
for i in range(103):
    val = (row_sums[i] + col_sums[(i + 7) % 103])
    secondary_chars.append(chr(val))

secondary_str = "".join(secondary_chars)
print(f"\nSecondary String (103 chars): {secondary_str}")
min_ord = min(ord(c) for c in secondary_str)
max_ord = max(ord(c) for c in secondary_str)
print(f"Rango de caracteres ASCII: {min_ord} ('{chr(min_ord)}') a {max_ord} ('{chr(max_ord)}')")
print(f"¿Esta exactamente en [80..117] (38 simbolos)? {80 <= min_ord and max_ord <= 117}")

# Base-38 decode
number = 0
for ch in secondary_str:
    digit = ord(ch) - 80
    number = number * 38 + digit

decoded_bytes = number.to_bytes(68, byteorder="big")
half = decoded_bytes[:32]
better_half = decoded_bytes[32:64]
trail = decoded_bytes[64:]

print("\n=== RESULTADO BASE-38 (68 BYTES) ===")
print("Half (32B hex):        ", half.hex())
print("Better half (32B hex): ", better_half.hex())
print("Trail (4B hex):        ", trail.hex())

# Chequeo contra direcciones Bitcoin
import base58
import ecdsa

def check_keys(name, priv_bytes):
    sk = ecdsa.SigningKey.from_string(priv_bytes, curve=ecdsa.SECP256k1)
    vk = sk.get_verifying_key()
    pub_uncomp = b"\x04" + vk.to_string()
    h160_un = hashlib.new('ripemd160', hashlib.sha256(pub_uncomp).digest()).digest()
    addr_un = base58.b58encode_check(b"\x00" + h160_un).decode()
    
    x = vk.to_string()[:32]
    y_last = vk.to_string()[-1]
    pub_comp = (b"\x02" if y_last % 2 == 0 else b"\x03") + x
    h160_co = hashlib.new('ripemd160', hashlib.sha256(pub_comp).digest()).digest()
    addr_co = base58.b58encode_check(b"\x00" + h160_co).decode()
    print(f"\n{name}:")
    print(f"  P2PKH (uncompressed): {addr_un}")
    print(f"  P2PKH (compressed):   {addr_co}")

check_keys("HALF", half)
check_keys("BETTER HALF", better_half)

