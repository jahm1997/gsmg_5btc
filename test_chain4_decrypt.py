import hashlib
from Crypto.Cipher import AES

with open("puzzles/gsmg_5btc/cosmic_decrypted_1327.bin", "rb") as f:
    cc = f.read()

cc_slice = cc[158:][:1168]
mask = bytes.fromhex("b657264f2f6e6921")
xored = bytes(b ^ mask[i % len(mask)] for i, b in enumerate(cc_slice))

print(f"XORed empieza por: {xored[:16]}")
salt = xored[8:16]
ct = xored[16:]
print(f"Salt extraido de XORed: {salt.hex()}")
print(f"Ciphertext len: {len(ct)}")

# Password componentes segun Issue #108:
# E_C = 38d4f4c90cb45fdfc8cff50d0ed1c5
# Password = E_C || E_S || E_B[:2]
# E_S = 740a25de...
# Password finaliza en a259cc

E_C = bytes.fromhex("38d4f4c90cb45fdfc8cff50d0ed1c5") # 15 bytes

def evp_bytes_to_key(password, s, key_len=32, iv_len=16):
    d = b""
    d_i = b""
    while len(d) < key_len + iv_len:
        d_i = hashlib.md5(d_i + password + s).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

# Probar password con E_C directo o combinaciones
for pw_candidate in [
    ("E_C raw", E_C),
    ("E_C hex", E_C.hex().encode()),
    ("E_C || 740a25de || 59cc (bytes)", E_C + bytes.fromhex("740a25de59cc")),
    ("E_C || 740a25de || a259cc (bytes)", E_C + bytes.fromhex("740a25dea259cc"))
]:
    name, pw = pw_candidate
    k, iv = evp_bytes_to_key(pw, salt)
    cipher = AES.new(k, AES.MODE_CBC, iv)
    pt = cipher.decrypt(ct)
    pad = pt[-1]
    unp = pt[:-pad] if 1 <= pad <= 16 and pt[-pad:] == bytes([pad])*pad else None
    print(f"\n--- Probando: {name} ---")
    print(f"  Snippet pt: {pt[:60]}")
    if unp:
        print(f"  [!] UNPADDED MATCH ({len(unp)}B): SHA-256 = {hashlib.sha256(unp).hexdigest()}")
        if hashlib.sha256(unp).hexdigest() == "e4269ed5fbb202a81e5e1aa6b5190fdd1ea126b2c8547ea7cdbdf45387ea135b":
            print("  [***] MATCH EXACTO CON SHA256 DE CHAIN4 (Issue #108)! [***]")

