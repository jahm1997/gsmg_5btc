import os, hashlib, base64
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

def load_oracle(filename):
    path = os.path.join('puzzles', 'gsmg_5btc', filename)
    with open(path, 'r', encoding='utf-8') as f:
        data = f.read().strip()
    return base64.b64decode(data)

salph_ct = load_oracle('ct_salphaseion.txt')
p32_ct = load_oracle('ct_p32_trailing.txt')

def evp_bytes_to_key(passphrase: bytes, salt: bytes, key_len=32, iv_len=16, md='md5'):
    digest = hashlib.md5 if md == 'md5' else hashlib.sha256
    dtmp = b''
    key_iv = b''
    while len(key_iv) < (key_len + iv_len):
        h = digest()
        if dtmp:
            h.update(dtmp)
        h.update(passphrase)
        h.update(salt)
        dtmp = h.digest()
        key_iv += dtmp
    return key_iv[:key_len], key_iv[key_len:key_len + iv_len]

def try_decrypt(oracle_ct, passphrase_bytes, name=''):
    salt = oracle_ct[8:16]
    ciphertext = oracle_ct[16:]
    for md in ['md5', 'sha256']:
        key, iv = evp_bytes_to_key(passphrase_bytes, salt, 32, 16, md)
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        decryptor = cipher.decryptor()
        try:
            pt = decryptor.update(ciphertext) + decryptor.finalize()
            pad = pt[-1]
            if 1 <= pad <= 16:
                if pt[-pad:] == bytes([pad]) * pad:
                    valid_pt = pt[:-pad]
                    printable = sum(1 for b in valid_pt if 32 <= b <= 126 or b in (10, 13))
                    if printable / len(valid_pt) > 0.70:
                        print(f"\n🎉🎉🎉 ¡¡¡BINGO HISTÓRICO EN {name} (KDF {md})!!! 🎉🎉🎉")
                        print(f"Passphrase: {passphrase_bytes}")
                        print(f"Texto plano: {valid_pt}")
                        return True
        except Exception:
            pass
    return False

candidates = [
    b'jb', b'JB', b'jrk bgrt', b'jrkbgrt', b'Jrk Bgrt',
    b'jelle', b'Jelle', b'JELLE',
    bytes.fromhex('226a62e7'), bytes.fromhex('e7465644'), bytes.fromhex('e7626a22'),
    bytes.fromhex('226262e7'), bytes.fromhex('e7464644'),
]

for c in candidates:
    try_decrypt(salph_ct, c, f'salph {c}')
    try_decrypt(p32_ct, c, f'p32 {c}')
    h = hashlib.sha256(c).hexdigest().encode('ascii')
    try_decrypt(salph_ct, h, f'salph sha256({c})')
    try_decrypt(p32_ct, h, f'p32 sha256({c})')

print('Completed clean JB checks: 0 hits.')

