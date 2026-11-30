import hashlib
from Crypto.Cipher import AES
import base64
import os

key_hex = "818af53daa3028449f125a2e4f47259ddf9b9d86e59ce6c4993a67ffd76bb402"
key_bytes = bytes.fromhex(key_hex)

targets = [
    "ct_cosmic.txt",
    "ct_salphaseion.txt",
    "ct_p32_trailing.txt",
    "ct_phase32.txt"
]

base_dir = "puzzles/gsmg_5btc"

def evp_bytes_to_key(password, salt, key_len=32, iv_len=16):
    d = b""
    d_i = b""
    while len(d) < key_len + iv_len:
        d_i = hashlib.md5(d_i + password + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

for t in targets:
    fpath = os.path.join(base_dir, t)
    if not os.path.exists(fpath):
        continue
    with open(fpath, "r", encoding="utf-8") as f:
        content = f.read().strip()
    
    # Puede ser base64 u openssl raw
    try:
        raw = base64.b64decode(content)
    except:
        raw = content.encode()
        
    print(f"\n================ Target: {t} (len raw={len(raw)}) ================")
    
    # 1. Modo Direct Hex Injection: key = key_bytes (o key_hex) con IV derivado o ceros
    if raw.startswith(b"Salted__"):
        salt = raw[8:16]
        ciphertext = raw[16:]
        
        # Modo A: OpenSSL pass = key_hex
        k, iv = evp_bytes_to_key(key_hex.encode(), salt)
        cipher = AES.new(k, AES.MODE_CBC, iv)
        pt = cipher.decrypt(ciphertext)
        print("A) OpenSSL con pass=key_hex:")
        print("  Snippet:", pt[:80])
        
        # Modo B: OpenSSL pass = key_bytes
        k, iv = evp_bytes_to_key(key_bytes, salt)
        cipher = AES.new(k, AES.MODE_CBC, iv)
        pt = cipher.decrypt(ciphertext)
        print("B) OpenSSL con pass=key_bytes:")
        print("  Snippet:", pt[:80])
        
        # Modo C: Direct Key Injection (-K key_hex) con IV derivado de salt (o IV = salt*2)
        cipher = AES.new(key_bytes, AES.MODE_CBC, salt * 2)
        pt = cipher.decrypt(ciphertext)
        print("C) AES Direct K=key_bytes, IV=salt*2:")
        print("  Snippet:", pt[:80])
    else:
        # Sin Salted__
        for iv_val in [b"\x00"*16, key_bytes[:16], key_bytes[16:]]:
            cipher = AES.new(key_bytes, AES.MODE_CBC, iv_val)
            pt = cipher.decrypt(raw[:len(raw) - (len(raw)%16)])
            print(f"Direct K=key_bytes, IV={iv_val.hex()[:8]}: {pt[:80]}")

