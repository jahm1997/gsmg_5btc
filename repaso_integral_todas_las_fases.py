import base64, hashlib
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

def evp_openssl(passphrase: bytes, salt: bytes, md='sha256', key_len=32, iv_len=16):
    d = b''; d_i = b''
    while len(d) < (key_len + iv_len):
        h = hashlib.new(md)
        if d_i: h.update(d_i)
        h.update(passphrase); h.update(salt)
        d_i = h.digest(); d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

def decrypt_openssl(blob_path, pw_bytes, md='sha256'):
    with open(blob_path, 'rb') as f:
        raw_txt = f.read().strip()
    raw = base64.b64decode(raw_txt) if not raw_txt.startswith(b'Salted__') else raw_txt
    salt = raw[8:16]
    ct = raw[16:]
    k, iv = evp_openssl(pw_bytes, salt, md)
    cipher = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend())
    dec = cipher.decryptor()
    pt = dec.update(ct) + dec.finalize()
    pad = pt[-1]
    if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
        return pt[:-pad]
    return pt

print("==================================================================")
print("REPASO INTEGRAL: DESENCRIPTACIÓN COMPLETA DE TODAS LAS FASES")
print("==================================================================")

# 1. Phase 2
try:
    pt_p2 = decrypt_openssl('puzzles/gsmg_5btc/ct_phase2.txt', b'eb3efb5151e6255994711fe8f2264427ceeebf88109e1d7fad5b0a8b6d07e5bf')
    print(f"\n--- [FASE 2 DESCIFRADA COMPLETA - {len(pt_p2)} bytes] ---")
    print(pt_p2.decode('utf-8', errors='replace'))
except Exception as e:
    print("Error en Fase 2:", e)

# 2. Phase 3
try:
    pt_p3 = decrypt_openssl('puzzles/gsmg_5btc/ct_phase3.txt', b'1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5')
    print(f"\n--- [FASE 3 DESCIFRADA COMPLETA - {len(pt_p3)} bytes] ---")
    print(pt_p3.decode('utf-8', errors='replace'))
except Exception as e:
    print("Error en Fase 3:", e)

# 3. ct_urlblob.txt - Que es este archivo?
print("\n--- [INSPECCIÓN ct_urlblob.txt] ---")
try:
    with open('puzzles/gsmg_5btc/ct_urlblob.txt', 'rb') as f:
        urlblob_raw = f.read().strip()
    print("Longitud raw:", len(urlblob_raw))
    print("Contenido:\n", urlblob_raw[:200])
except Exception as e:
    print("Aviso ct_urlblob:", e)

