import hashlib

key_hex = "818af53daa3028449f125a2e4f47259ddf9b9d86e59ce6c4993a67ffd76bb402"
salt = bytes.fromhex("2d3f6fe06dc950e6") # salt de ct_cosmic.txt

def evp_bytes_to_key(passw, s):
    d = b""
    d_i = b""
    while len(d) < 48:
        d_i = hashlib.md5(d_i + passw + s).digest()
        d += d_i
    return d[:32], d[32:48]

k1, iv1 = evp_bytes_to_key(bytes.fromhex(key_hex), salt)
print("Con binary password (bytes.fromhex):")
print("  -K", k1.hex())
print("  -iv", iv1.hex())

k2, iv2 = evp_bytes_to_key(key_hex.encode(), salt)
print("Con text password (key_hex.encode):")
print("  -K", k2.hex())
print("  -iv", iv2.hex())

