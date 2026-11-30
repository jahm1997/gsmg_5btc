import base64
import hashlib
from Crypto.Cipher import AES

# Blob corregido segun Issue #108
fixed_b64 = "U2FsdGVkX186tYU0hVJBXXUnBUO7C0+X4KUWnWkCvoZSxbRD3wNsGWVHefvdrd9zQvX0t8v3jPB4okpspxebRi6sE1BMl5HI8Rku+KejUqTvdWOX6nQjSpepXwGuN/jJ"
raw = base64.b64decode(fixed_b64)

salt = raw[8:16]
ct = raw[16:]
print(f"Salt: {salt.hex()} (esperado 3ab585348552415d)")
print(f"Ct len: {len(ct)}")

# Tokens de Issue #108
tokens_5 = [
    "matrixsumlist",
    "enter",
    "lastwordsbeforearchichoice",
    "thispassword",
    "matrixsumlist"
]

def evp_bytes_to_key(password, s, key_len=32, iv_len=16):
    d = b""
    d_i = b""
    while len(d) < key_len + iv_len:
        d_i = hashlib.md5(d_i + password + s).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

# Probar formas de password:
# 1. Concatenacion directa de strings
pw_concat = "".join(tokens_5).encode('utf-8')
# 2. XOR de SHA256 de los 5 tokens
h5 = [hashlib.sha256(t.encode('utf-8')).digest() for t in tokens_5]
xor5 = bytearray(h5[0])
for h in h5[1:]:
    for i in range(32):
        xor5[i] ^= h[i]

candidates = [
    ("Concatenacion directa", pw_concat),
    ("XOR binario (5 tokens)", bytes(xor5)),
    ("XOR hex (5 tokens)", xor5.hex().encode('utf-8'))
]

for name, pw in candidates:
    k, iv = evp_bytes_to_key(pw, salt)
    cipher = AES.new(k, AES.MODE_CBC, iv)
    pt = cipher.decrypt(ct)
    pad_val = pt[-1]
    unp = pt[:-pad_val] if 1 <= pad_val <= 16 and pt[-pad_val:] == bytes([pad_val])*pad_val else None
    print(f"\nModo: {name}")
    print(f"  Snippet pt: {pt}")
    if unp:
        print(f"  [!] UNPADDED ({len(unp)}B): {unp}")
        print(f"  SHA-256: {hashlib.sha256(unp).hexdigest()}")
        try:
            print(f"  Texto ASCII: {unp.decode('utf-8')}")
        except:
            pass

