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

with open('puzzles/gsmg_5btc/ct_phase32.txt', 'rb') as f:
    raw = base64.b64decode(f.read().strip())
salt = raw[8:16]
ct = raw[16:]
pw = b'250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c'

k, iv = evp_openssl(pw, salt, 'sha256')
cipher = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend())
dec = cipher.decryptor()
pt = dec.update(ct) + dec.finalize()
pad = pt[-1]
if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
    clean = pt[:-pad]
    print(f"Longitud total de texto descifrado en ct_phase32: {len(clean)} bytes")
    print("="*70)
    # Guardar en archivo para inspeccion completa
    with open('puzzles/gsmg_5btc/pt_phase32_completo_raw.bin', 'wb') as f_out:
        f_out.write(clean)
    
    # Imprimir desglosado
    lines = clean.split(b'\n')
    print(f"Total de líneas: {len(lines)}")
    for idx, line in enumerate(lines):
        print(f"--- LÍNEA {idx+1} (longitud {len(line)} bytes) ---")
        try:
            print(line.decode('utf-8'))
        except UnicodeDecodeError:
            try:
                print(line.decode('latin-1'))
            except Exception as e:
                print(f"Bytes no decodificables: {line[:60]}... (hex: {line[:30].hex()})")
    print("="*70)
else:
    print("Fallo el padding!")

