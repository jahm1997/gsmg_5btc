import base64, hashlib
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

def cargar_oraculo(path: str) -> bytes:
    with open(path, 'rb') as f:
        data = f.read().strip()
    return base64.b64decode(data) if not data.startswith(b'Salted__') else data

SALPH_RAW = cargar_oraculo('puzzles/gsmg_5btc/ct_salphaseion.txt')
P32_RAW = cargar_oraculo('puzzles/gsmg_5btc/ct_p32_trailing.txt')

ORACULOS = {
    'salph_inner (80B)': SALPH_RAW,
    'p32_trailing (80B)': P32_RAW
}

def evp_bytes_to_key(password: bytes, salt: bytes, hash_func=hashlib.sha256, key_len=32, iv_len=16):
    d, d_i = b'', b''
    while len(d) < (key_len + iv_len):
        d_i = hash_func(d_i + password + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

def intentar_descifrado(ct_raw: bytes, pwd_bytes: bytes, hash_func):
    salt = ct_raw[8:16]
    ct = ct_raw[16:]
    key, iv = evp_bytes_to_key(pwd_bytes, salt, hash_func)
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    dec = cipher.decryptor()
    try:
        pt = dec.update(ct) + dec.finalize()
        pad = pt[-1]
        if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
            clean = pt[:-pad]
            if len(clean) > 0:
                printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                ratio = printable / len(clean)
                if ratio >= 0.65:
                    return clean, ratio
    except Exception:
        pass
    return b'', 0.0

candidatos_5x5 = [
    "HHDHILCTWVEITNCIOHEHOIORC",
    "hhdhilctwveitnciohehoiorc",
    "HLEIOHCIOIDTTHOHWNERIVCHC",
    "hleiohcioidtthohwnerivchc",
    "HCTEC",
    "IWTOO"
]

cands_pw = set()
for c in candidatos_5x5:
    b = c.encode('utf-8')
    cands_pw.add(b)
    cands_pw.add(b + b'\n')
    cands_pw.add(hashlib.sha256(b).hexdigest().encode('utf-8'))
    cands_pw.add(hashlib.sha256(b).digest())
    
    # Cruces con thispassword y enter
    for pfx in [b"thispassword", b"thispassword ", b"thispassword\n"]:
        cands_pw.add(pfx + b)
        cands_pw.add(b + pfx)
        cands_pw.add(hashlib.sha256(pfx + b).hexdigest().encode('utf-8'))

print(f"Total candidatos 5x5 a probar: {len(cands_pw)}")

hits = []
for oname, ct_raw in ORACULOS.items():
    for pw in cands_pw:
        for hfunc in [hashlib.sha256, hashlib.md5]:
            pt, ratio = intentar_descifrado(ct_raw, pw, hfunc)
            if pt:
                hits.append((oname, pw[:40], hfunc.__name__, pt, ratio))
                print(f"🎯 [HIT EN {oname}] KDF: {hfunc.__name__} | Ratio: {ratio:.2f}")
                print(f"   Clave: {repr(pw[:40])}")
                print(f"   Texto: {pt}")

print(f"Hits encontrados: {len(hits)}")

