import hashlib
from Crypto.Cipher import AES
import base64

tokens = [
    "matrixsumlist",
    "enter",
    "lastwordsbeforearchichoice",
    "thispassword",
    "matrixsumlist",
    "yourlastcommand",
    "secondanswer"
]

hashes = [hashlib.sha256(t.encode('utf-8')).digest() for t in tokens]
master_xor = bytearray(hashes[0])
for h in hashes[1:]:
    for i in range(32):
        master_xor[i] ^= h[i]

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

k, iv = evp_bytes_to_key(bytes(master_xor), salt)
cipher = AES.new(k, AES.MODE_CBC, iv)
pt = cipher.decrypt(ciphertext)
unpadded = pt[:-pt[-1]]

print(f"=== CT_COSMIC DESENCRIPTADO CON EXITO ===")
print(f"Longitud unpadded: {len(unpadded)} bytes")
print(f"SHA-256: {hashlib.sha256(unpadded).hexdigest()}")

with open("puzzles/gsmg_5btc/cosmic_decrypted_1327.bin", "wb") as f:
    f.write(unpadded)
print("Guardado en puzzles/gsmg_5btc/cosmic_decrypted_1327.bin")

# Analizar contenido de los 1327 bytes
print("\nPrimeros 200 bytes en repr:")
print(repr(unpadded[:200]))

print("\nUltimos 200 bytes en repr:")
print(repr(unpadded[-200:]))

# Buscar si contiene texto ASCII imprimible
import re
ascii_strings = re.findall(b'[A-Za-z0-9_\-\.\s:,]{5,}', unpadded)
print(f"\nCadenas ASCII de al menos 5 chars encontradas ({len(ascii_strings)}):")
for s in ascii_strings[:20]:
    print(" ->", s)

