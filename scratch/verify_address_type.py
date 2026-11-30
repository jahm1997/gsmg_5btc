import hashlib

address = "1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe"

# Base58 decode
b58_digits = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
num = 0
for c in address:
    num = num * 58 + b58_digits.index(c)

full_bytes = num.to_bytes(25, byteorder='big')
version = full_bytes[0]
pubkey_hash = full_bytes[1:21]
checksum = full_bytes[21:]

# Verify checksum
h = hashlib.sha256(hashlib.sha256(full_bytes[:21]).digest()).digest()[:4]
print("Address:", address)
print("Version:", version, "(0x00 = P2PKH Mainnet)")
print("Pubkey Hash (20 bytes):", pubkey_hash.hex())
print("Checksum valid:", checksum == h)
