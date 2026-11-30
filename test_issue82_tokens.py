import hashlib
from Crypto.Cipher import AES
import base64
import os

tokens = [
    "matrixsumlist",
    "enter",
    "lastwordsbeforearchichoice",
    "thispassword",
    "matrixsumlist",
    "yourlastcommand",
    "secondanswer"
]

print("=== CALCULANDO MASTER XOR KEY SEGUN ISSUE #82 ===")
hashes = [hashlib.sha256(t.encode('utf-8')).digest() for t in tokens]
master_xor = bytearray(hashes[0])
for h in hashes[1:]:
    for i in range(32):
        master_xor[i] ^= h[i]

key_hex = master_xor.hex()
print(f"Master XOR Key: {key_hex}")

def evp_bytes_to_key(password, salt, key_len=32, iv_len=16):
    d = b""
    d_i = b""
    while len(d) < key_len + iv_len:
        d_i = hashlib.md5(d_i + password + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

target_file = "puzzles/gsmg_5btc/ct_cosmic.txt"
with open(target_file, "r", encoding="utf-8") as f:
    raw = base64.b64decode(f.read().strip())

salt = raw[8:16]
ciphertext = raw[16:]
print(f"ct_cosmic salt: {salt.hex()}, ct len: {len(ciphertext)}")

# Probar password binario vs password hex
for name, pw in [("Binary (bytes)", bytes(master_xor)), ("Hex (string)", key_hex.encode('utf-8'))]:
    k, iv = evp_bytes_to_key(pw, salt)
    cipher = AES.new(k, AES.MODE_CBC, iv)
    pt = cipher.decrypt(ciphertext)
    
    # Check PKCS#7
    pad_val = pt[-1]
    unpadded = pt[:-pad_val] if 1 <= pad_val <= 16 and pt[-pad_val:] == bytes([pad_val])*pad_val else None
    
    sha_pt = hashlib.sha256(pt).hexdigest()
    sha_unpadded = hashlib.sha256(unpadded).hexdigest() if unpadded else "N/A"
    
    print(f"\n--- Modo: {name} ---")
    print(f"  SHA-256 pt ({len(pt)}B): {sha_pt}")
    print(f"  SHA-256 unpadded ({len(unpadded) if unpadded else 0}B): {sha_unpadded}")
    print(f"  Snippet pt[:100]: {pt[:100]}")
    if unpadded:
        print(f"  [!] UNPADDED MATCH: len={len(unpadded)}")
        if sha_unpadded == "4f7a1e4efe4bf6c5581e32505c019657cb7b030e90232d33f011aca6a5e9c081":
            print("  [***] BINGO EXACTO CON HASH DE ISSUE #82! [***]")

