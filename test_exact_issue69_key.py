import base64
from Crypto.Cipher import AES
import os

key_hex = "6ac438facf366702b60d6dfcebd39815b582f19b591b3fdf69240c6966f4fc23"
iv_hex = "c6ff2e39d98843bc3c26b8a33a15b5c9"

key = bytes.fromhex(key_hex)
iv = bytes.fromhex(iv_hex)

targets = [
    "ct_cosmic.txt",
    "ct_salphaseion.txt",
    "ct_p32_trailing.txt",
    "ct_phase32.txt",
    "ct_phase2.txt"
]

base_dir = "puzzles/gsmg_5btc"

print(f"Probando Llave exacta: {key_hex}")
print(f"Probando IV exacto: {iv_hex}")

for t in targets:
    fpath = os.path.join(base_dir, t)
    if not os.path.exists(fpath):
        continue
    with open(fpath, "r", encoding="utf-8") as f:
        content = f.read().strip()
    
    try:
        raw = base64.b64decode(content)
    except:
        raw = content.encode()
        
    print(f"\nTarget: {t} (len raw={len(raw)})")
    if raw.startswith(b"Salted__"):
        ct = raw[16:]
        salt = raw[8:16]
        print(f"  Salt en archivo: {salt.hex()}")
    else:
        ct = raw
        
    if len(ct) % 16 != 0:
        print(f"  Ct len={len(ct)} no es multiplo de 16, recortando a {len(ct) - (len(ct)%16)}")
        ct = ct[:len(ct) - (len(ct)%16)]
        
    cipher = AES.new(key, AES.MODE_CBC, iv)
    pt = cipher.decrypt(ct)
    print("  Decrypted snippet:", pt[:120])
    try:
        txt = pt.decode('utf-8', errors='ignore')
        if any(c.isalnum() for c in txt[:40]):
            print("  Texto legible:", repr(txt[:120]))
    except:
        pass

