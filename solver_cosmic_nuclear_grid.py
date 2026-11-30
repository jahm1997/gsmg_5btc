import base64
import hashlib
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# Cargar ct_cosmic.txt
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

def try_dec(pwd_bytes, hname):
    key, iv = evp_kdf(pwd_bytes, salt, hname)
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
                return clean, ratio
    except Exception:
        pass
    return None, 0

# Candidatos precisos de T1 (Yellow y Blue desglosados):
T1_CANDS = [
    # Cadenas de caracteres canónicas 12:6
    "bgfceabbaebhhffcci",
    "bbaebhhffccibgfcea",
    "bgfcea bbaebhhffcci",
    "bbaebhhffcci bgfcea",
    # Sumas de valores (26 y 69)
    "26 69", "69 26", "2669", "6926",
    # Sumas de primos (304 y 461)
    "304 461", "461 304", "304461", "461304",
    # Punteros y totales
    "45 82", "82 45", "4582", "8245",
    "479 484", "484 479", "479484", "484479",
    # Supervivientes 18
    "bbbaegbhhfffccecia"
]

T2_CANDS = [
    "matrixsumlist",
    "6108766549978798108108736759668",
    "101"
]

T3_CANDS = [
    "lastwordsbeforearchichoice",
    "ciao bella o", "ciaobellao",
    "ciao bella", "ciaobella",
    "87910368142999120684784189035616656784570083818306079919781"
]

T4_CANDS = [
    "point to yin", "pointtoyin",
    "yinyang", "yin yang",
    "82", "45", "86", "127",
    "salvation"
]

SEPARATORS = ["", " ", ".", "\n"]

print("Probando cuadrícula nuclear sobre ct_cosmic.txt...")
total_probadas = 0
hits = []

for t1 in T1_CANDS:
    for t2 in T2_CANDS:
        for t3 in T3_CANDS:
            for t4 in T4_CANDS:
                for sep in SEPARATORS:
                    p = f"{t1}{sep}{t2}{sep}{t3}{sep}{t4}"
                    targets = [
                        p.encode('utf-8'),
                        hashlib.sha256(p.encode('utf-8')).hexdigest().encode('utf-8'),
                        hashlib.sha256(p.encode('utf-8')).digest()
                    ]
                    for target in targets:
                        for hname in ['md5', 'sha256']:
                            total_probadas += 1
                            pt, r = try_dec(target, hname)
                            if pt:
                                hits.append((p, hname, r, pt))
                                print(f"\n🔥🔥🔥 ¡¡¡BOOM HIT CÓSMICO LEGÍTIMO!!! 🔥🔥🔥")
                                print(f"  Pass: {p} | KDF: {hname} | Ratio: {r:.2f}")
                                print(f"  Plaintext:\n{pt[:200]}\n")

print(f"Total pruebas ejecutadas: {total_probadas}")
if not hits:
    print("0 hits legibles con ratio >= 0.70.")
else:
    print(f"¡TOTAL HITS LEGÍTIMOS: {len(hits)}!")

