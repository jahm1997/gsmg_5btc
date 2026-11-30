import base64
import hashlib
import os
import itertools
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# 1. Cargar ct_salphaseion.txt y ct_cosmic.txt
def load_ct(path):
    with open(path, 'rb') as f:
        data = f.read().strip()
    if data.startswith(b'Salted__'):
        return data
    b = base64.b64decode(data)
    if b.startswith(b'Salted__'):
        return b
    raise ValueError("Formato de ciphertext no reconocido")

ct_salph = load_ct('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/ct_salphaseion.txt')
ct_cosmic = load_ct('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/ct_cosmic.txt')

print("Ciphertexts cargados:")
print(f"  SalPhaseIon: salt={ct_salph[8:16].hex()} | CT len={len(ct_salph)-16}")
print(f"  Cosmic:      salt={ct_cosmic[8:16].hex()} | CT len={len(ct_cosmic)-16}")

# 2. EVP KDF
def evp_md5(pwd, salt, key_len=32, iv_len=16):
    d, d_i = b'', b''
    while len(d) < (key_len + iv_len):
        d_i = hashlib.md5(d_i + pwd + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

def evp_sha256(pwd, salt, key_len=32, iv_len=16):
    d, d_i = b'', b''
    while len(d) < (key_len + iv_len):
        d_i = hashlib.sha256(d_i + pwd + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

def h8_rev(b: bytes) -> bytes:
    return bytes(int(f'{byte:08b}'[::-1], 2) for byte in b)[::-1]

def probar_descifrado(raw_data, pwd_bytes, kdf_name, kdf_func):
    salt = raw_data[8:16]
    ct = raw_data[16:]
    key, iv = kdf_func(pwd_bytes, salt)
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    dec = cipher.decryptor()
    try:
        pt = dec.update(ct) + dec.finalize()
        pad = pt[-1]
        if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
            clean = pt[:-pad]
            printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
            ratio = printable / len(clean)
            if ratio >= 0.70:
                return clean
    except Exception:
        pass
    return None

# 3. Vocabulario nuclear de SalPhaseIon
CORE_KEYS = [
    # Valores de puntero y FÓRMULA 14 / 15 / 16
    "82", "45", "127", "82 45", "45 82", "37", "5", "5btc", "5 btc",
    "g", "11", "ia", "ae", "bbb", "gbhhfffccec",
    "fefefe", "#fefefe", "fe", "254", "163", "164", "7,4", "7 4",
    # Textos de faed
    "point to yin", "pointtoyin", "point to the yin", "yin", "yinyang",
    "for here even soviet", "forhereevensoviet", "even soviet",
    "bit here reverse", "bitherereverse",
    # Sentimientos de salvación
    "salvation", "hope", "peace", "grace", "faith", "love", "light",
    "deliverance", "redemption", "freedom", "liberty", "resurrection",
    "life", "eternal", "glory", "bliss", "serenity", "purity",
    "the feeling of salvation", "feeling of salvation",
    "theseedisplanted", "gsmg.io/theseedisplanted",
    "theseedisplafted", "theseedispla~ted"
]

CANDIDATES_SALPH = set()
for k in CORE_KEYS:
    CANDIDATES_SALPH.add(k)
    CANDIDATES_SALPH.add(k.upper())
    CANDIDATES_SALPH.add(k.capitalize())
    # Wrappers con thispassword y \n
    CANDIDATES_SALPH.add(f"thispassword\n{k}")
    CANDIDATES_SALPH.add(f"thispassword\n{k.upper()}")
    CANDIDATES_SALPH.add(f"thispassword{k}")
    CANDIDATES_SALPH.add(f"thispassword {k}")
    CANDIDATES_SALPH.add(f"{k}\nthispassword")
    CANDIDATES_SALPH.add(f"thispassword\n{k}\n")

print(f"Total candidatos para salph_inner: {len(CANDIDATES_SALPH)}")

hits_salph = []
for cand in CANDIDATES_SALPH:
    b_cand = cand.encode('utf-8')
    variants = [b_cand, h8_rev(b_cand)]
    for var in variants:
        for kname, kfunc in [("md5", evp_md5), ("sha256", evp_sha256)]:
            pt = probar_descifrado(ct_salph, var, kname, kfunc)
            if pt:
                hits_salph.append((cand, kname, pt))
                print(f"\n🔥🔥🔥 ¡HIT EN SALPHASEION! 🔥🔥🔥")
                print(f"  Cand: {cand} | KDF: {kname}")
                print(f"  Texto: {pt.decode('latin1', errors='replace')}\n")

if not hits_salph:
    print("SalPhaseIon: 0 hits en candidatos base directos.")
else:
    print(f"SalPhaseIon: {len(hits_salph)} HITS!")

