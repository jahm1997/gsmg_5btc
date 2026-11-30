import base64
import hashlib
from Crypto.Cipher import AES

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

with open(f"{BASE_DIR}/ct_phase32.txt", 'r') as f:
    ct_p32_b64 = f.read().strip()

key_p32 = hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode('ascii')

# OpenSSL decrypt
raw = base64.b64decode(ct_p32_b64)
salt = raw[8:16]
ct = raw[16:]

# EVP bytestokey
d = b''; d_i = b''
while len(d) < 48:
    d_i = hashlib.sha256(d_i + key_p32 + salt).digest()
    d += d_i
k = d[:32]; iv = d[32:48]

cipher = AES.new(k, AES.MODE_CBC, iv)
pt = cipher.decrypt(ct)
pad = pt[-1]
pt_clean = pt[:-pad]

print("Phase 3.2 Plaintext total length:", len(pt_clean))
print("\n--- Last 300 characters of Phase 3.2 Plaintext ---")
print(pt_clean[-300:].decode('latin1', errors='replace'))
