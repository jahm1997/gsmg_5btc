import base64
import hashlib
import itertools
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# Cargar ct_cosmic
with open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/ct_cosmic.txt', 'rb') as f:
    d = f.read().strip()
raw = base64.b64decode(d) if not d.startswith(b'Salted__') else d
salt = raw[8:16]
ct = raw[16:]

def evp_kdf(pwd, salt, hash_name='md5', key_len=32, iv_len=16):
    h = hashlib.sha256 if hash_name == 'sha256' else hashlib.md5
    d, d_i = b'', b''
    while len(d) < (key_len + iv_len):
        d_i = h(d_i + pwd + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

def try_decrypt(pwd_bytes, hname):
    key, iv = evp_kdf(pwd_bytes, salt, hname)
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    dec = cipher.decryptor()
    try:
        pt = dec.update(ct) + dec.finalize()
        pad = pt[-1]
        if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
            clean = pt[:-pad]
            # Comprobar si parece clave privada WIF (empieza por 5, K o L en base58) o texto legible
            printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
            ratio = printable / len(clean)
            if ratio >= 0.70 or b'5' in clean[:3] or b'K' in clean[:3] or b'L' in clean[:3] or b'bitcoin' in clean.lower():
                return clean
    except Exception:
        pass
    return None

T1_LIST = [
    "yellowblueprimes",
    "45 82", "82 45", "4582", "8245",
    "479 484", "484 479", "479 485", "485 479",
    "bbbaegbhhfffccecia",
    "theseedisplanted",
    "24"
]

T2_LIST = [
    "matrixsumlist",
    "6108766549978798108108736759668",
    "101"
]

T3_LIST = [
    "lastwordsbeforearchichoice",
    "87910368142999120684784189035616656784570083818306079919781"
]

T4_LIST = [
    "yinyang", "yin yang",
    "point to yin", "pointtoyin",
    "86 86", "86", "172",
    "salvation",
    "127"
]

SEPARATORS = ["", " ", ".", "_", ":", "\n"]

print("Generando combinaciones de los 4 términos cósmicos...")
CANDIDATES = set()

for t1 in T1_LIST:
    for t2 in T2_LIST:
        for t3 in T3_LIST:
            for t4 in T4_LIST:
                for sep in SEPARATORS:
                    cand = f"{t1}{sep}{t2}{sep}{t3}{sep}{t4}"
                    CANDIDATES.add(cand)
                    # Y variantes en minúsculas/mayúsculas si aplica
                    CANDIDATES.add(cand.lower())

print(f"Total contraseñas cósmicas ensambladas: {len(CANDIDATES)}")

hits = []
for idx, c in enumerate(CANDIDATES):
    b = c.encode('utf-8')
    for hname in ['md5', 'sha256']:
        pt = try_decrypt(b, hname)
        if pt:
            hits.append((c, hname, pt))
            print(f"\n🔥🔥🔥 ¡¡¡BOOM HIT CÓSMICO EN EL PREMIO MAYOR (5 BTC)!!! 🔥🔥🔥")
            print(f"  Clave: {c}")
            print(f"  KDF: {hname}")
            print(f"  Plaintext:\n{pt.decode('latin1', errors='replace')}\n")

if not hits:
    print("Cosmic: 0 hits en la primera cuadrícula de ensamblaje cósmico.")
else:
    print(f"¡TOTAL HITS CÓSMICOS: {len(hits)}!")

