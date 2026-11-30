import base58

addr1 = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"
addr2 = "17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa"

print(f"addr1: {addr1} (len {len(addr1)})")
print(f"addr2: {addr2} (len {len(addr2)})")

raw1 = base58.b58decode(addr1)
raw2 = base58.b58decode(addr2)

print(f"raw1 (25 bytes): {raw1.hex()}")
print(f"raw2 (25 bytes): {raw2.hex()}")

h160_1 = raw1[1:21]
h160_2 = raw2[1:21]

print(f"hash160_1 (20 bytes): {h160_1.hex()}")
print(f"hash160_2 (20 bytes): {h160_2.hex()}")

# 1. XOR of the two 20-byte hash160s
xor_h160 = bytes([h160_1[i] ^ h160_2[i] for i in range(20)])
print(f"\nXOR(hash160_1, hash160_2): {xor_h160.hex()}")
print(f"ASCII of XOR: {xor_h160}")
pr_xor = sum(1 for b in xor_h160 if 32 <= b <= 126) / 20
print(f"Printable ratio of XOR hash160: {pr_xor:.2f}")

# 2. Add and Sub of the two 20-byte hash160s
add_h160 = bytes([(h160_1[i] + h160_2[i]) % 256 for i in range(20)])
sub_h160 = bytes([(h160_1[i] - h160_2[i]) % 256 for i in range(20)])
print(f"ADD(hash160): {add_h160.hex()} | ASCII: {add_h160}")
print(f"SUB(hash160): {sub_h160.hex()} | ASCII: {sub_h160}")

# 3. Character-by-character on the 34 Base58 characters
xor_chars = bytes([ord(addr1[i]) ^ ord(addr2[i]) for i in range(34)])
diff_chars = [(ord(addr1[i]) - ord(addr2[i])) for i in range(34)]
diff_mod26 = "".join(chr(ord('a') + (ord(addr1[i].lower()) - ord(addr2[i].lower())) % 26) 
                     if addr1[i].isalpha() and addr2[i].isalpha() else '?' for i in range(34))

print(f"\nXOR of 34 chars: {xor_chars.hex()}")
print(f"ASCII of XOR chars: {xor_chars}")
print(f"diff mod 26: {diff_mod26}")

# 4. Base58 alphabet index operations
b58_alpha = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
b58_idx1 = [b58_alpha.index(c) for c in addr1]
b58_idx2 = [b58_alpha.index(c) for c in addr2]

b58_xor = [b58_idx1[i] ^ b58_idx2[i] for i in range(34)]
b58_add58 = "".join(b58_alpha[(b58_idx1[i] + b58_idx2[i]) % 58] for i in range(34))
b58_sub58 = "".join(b58_alpha[(b58_idx1[i] - b58_idx2[i]) % 58] for i in range(34))

print(f"\nBase58 ADD mod 58: {b58_add58}")
print(f"Base58 SUB mod 58: {b58_sub58}")

# Check if b58_xor mapped to ASCII
b58_xor_ascii = "".join(chr(x + 32) if 0 <= x + 32 <= 126 else '?' for x in b58_xor)
print(f"Base58 XOR (+32): {b58_xor_ascii}")

