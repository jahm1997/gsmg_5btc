import base64
import hashlib
import os
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# 1. Cargar los oráculos
ORACLES = {}
def load_oracle(name, path):
    if os.path.exists(path):
        with open(path, 'rb') as f:
            data = f.read().strip()
            if data.startswith(b'Salted__'):
                ORACLES[name] = data
            else:
                try:
                    b = base64.b64decode(data)
                    if b.startswith(b'Salted__'):
                        ORACLES[name] = b
                except Exception:
                    pass

load_oracle('salph_inner', 'c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/ct_salphaseion.txt')
load_oracle('cosmic', 'c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/ct_cosmic.txt')
load_oracle('p32_trailing', 'c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/ct_p32_trailing.txt')
load_oracle('urlblob', 'c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/ct_urlblob.txt')

def evp_md5(password_bytes, salt, key_len=32, iv_len=16):
    d = b''; d_i = b''
    while len(d) < (key_len + iv_len):
        d_i = hashlib.md5(d_i + password_bytes + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

def evp_sha256(password_bytes, salt, key_len=32, iv_len=16):
    d = b''; d_i = b''
    while len(d) < (key_len + iv_len):
        d_i = hashlib.sha256(d_i + password_bytes + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

# Fragmentos de DBBI:
# f1='b', f2='b', f3='b', f4='ae', f5='gbhhfffccec', f6='ia'
# Con espacios: 'b b b ae gbhhfffccec ia'
# Con VIC: 'T T T RH PTEEEIIINNHN IR'

FRAG_CANDS = [
    # Formatos directos con espacios
    "b b b ae gbhhfffccec ia",
    "bbbae gbhhfffccecia",
    "bbbaegbhhfffccecia",
    "b b b ae gbhhfffccec  ia",
    # Mapeo VIC
    "T T T RH PTEEEIIINNHN IR",
    "TTTRHPTEEEIIINNHNIR",
    "T T T RH PT E III NN H N IR",
    "ttt rh pteeeiiinnhn ir",
    "tttrhpteeeiiinnhnir",
    # Simplificado
    "tttrhpteinhnir",
    "T T T RH PTEINHN IR",
    # Los 18 números primos de los supervivientes
    "2 5 11 17 19 29 31 37 41 43 47 53 59 61 67 71 83 89",
    "2511171929313741434753596167718389",
    # Combinaciones con la suma 18 y el bloque 208
    "18 36 172", "18 208", "18208", "20818",
    # Mapeo decimal
    "202020150728866633530091"
]

# Envoltorios con thispassword y enter
WRAPPERS = ["", "thispassword", "thispassword\n", "enter\n", "thispasswordenter"]

CANDIDATES = set()
for fc in FRAG_CANDS:
    CANDIDATES.add(fc)
    CANDIDATES.add(fc.lower())
    CANDIDATES.add(fc.upper())
    for w in WRAPPERS:
        if w:
            CANDIDATES.add(f"{w}{fc}")
            CANDIDATES.add(f"{w} {fc}")
            CANDIDATES.add(f"{w}\n{fc}")
            CANDIDATES.add(f"{fc}\n{w}")

# Agregar hashes SHA256 de cada uno
extra = set()
for c in list(CANDIDATES):
    b = c.encode('utf-8')
    extra.add(hashlib.sha256(b).hexdigest())
    extra.add(hashlib.md5(b).hexdigest())

CANDIDATES.update(extra)
print(f"Total contraseñas generadas a partir de los 6 fragmentos: {len(CANDIDATES)}")

hits = []
total_eval = 0

for pwd in CANDIDATES:
    pb = pwd.encode('utf-8')
    for kdf_name, kdf_func in [("md5", evp_md5), ("sha256", evp_sha256)]:
        for oname, raw in ORACLES.items():
            total_eval += 1
            salt = raw[8:16]
            ct = raw[16:]
            key, iv = kdf_func(pb, salt)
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
                        hit = {
                            'oracle': oname,
                            'kdf': kdf_name,
                            'pwd': pwd,
                            'ratio': ratio,
                            'pt': clean[:100].decode('latin1', errors='replace')
                        }
                        hits.append(hit)
                        print(f"\n🔥🔥🔥 ¡¡¡BOOM HIT EN {oname.upper()}!!! 🔥🔥🔥")
                        print(f"  Password: {pwd}")
                        print(f"  KDF: {kdf_name} | Ratio: {ratio:.2f}")
                        print(f"  Plaintext: {hit['pt']}\n")
            except Exception:
                pass

print(f"Batería concluida: {total_eval} descifrados evaluados.")
if not hits:
    print("0 hits en esta primera prueba de fragmentos.")
else:
    print(f"¡{len(hits)} hits encontrados!")

