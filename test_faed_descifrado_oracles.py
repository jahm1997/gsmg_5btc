import os
import hashlib
import base64
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# Load Oracles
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

def evp_md5(pwd_bytes, s, key_len=32, iv_len=16):
    d = b''
    d_i = b''
    while len(d) < (key_len + iv_len):
        d_i = hashlib.md5(d_i + pwd_bytes + s).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

def evp_sha256(pwd_bytes, s, key_len=32, iv_len=16):
    d = b''
    d_i = b''
    while len(d) < (key_len + iv_len):
        d_i = hashlib.sha256(d_i + pwd_bytes + s).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

def check(key_cand):
    if not key_cand: return False
    p = key_cand.encode('utf-8') if isinstance(key_cand, str) else key_cand
    for kdf_name, fn in [("md5", evp_md5), ("sha256", evp_sha256)]:
        for name, raw in ORACLES.items():
            salt = raw[8:16]
            ct = raw[16:]
            k, iv = fn(p, salt)
            cipher = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend())
            dec = cipher.decryptor()
            try:
                pt = dec.update(ct) + dec.finalize()
                pad = pt[-1]
                if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
                    clean = pt[:-pad]
                    printable = sum(1 for b in clean if 32 <= b <= 126 or b in (10, 13))
                    if printable / len(clean) >= 0.7:
                        print(f"\n🎉🎉🎉 GENUINE HIT! Oracle: {name} (KDF: {kdf_name}) | Key: '{key_cand}' | Text: {clean} 🎉🎉🎉")
                        return True
            except Exception:
                pass
    return False

with open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/faed_vic_descifrado_candidato.txt', 'r') as f:
    text = f.readline().strip()

print(f"Texto candidato cargado (len {len(text)}): {text[:60]}...")

# Candidates:
# 1. Full text, lowercase, uppercase
cands = [text, text.lower()]

# 2. Sentences / blocks within the text
# Note: 'YIN' at 125, 'BIT' at 140, 'KNOW HINT' at 179..187, 'FOR HERE EVEN' at 218..228, 'OUT THEM' at 405..411
phrases_in_text = [
    text[120:145], text[125:145], text[175:195], text[210:235], text[400:436],
    text[120:145].lower(), text[125:145].lower(), text[175:195].lower(), text[210:235].lower(), text[400:436].lower()
]
cands.extend(phrases_in_text)

# 3. ying yang / yin yang variants
yy_variants = [
    "ying yang", "yingyang", "Ying Yang", "YING YANG",
    "yin yang", "yinyang", "Yin Yang", "YIN YANG",
    "the feeling of salvation ying yang",
    "the feeling of salvation yin yang",
    "ying yang salvation", "yin yang salvation"
]
cands.extend(yy_variants)

# 4. In the Cosmic Formula:
# yellowblueprimes . matrixsumlist . lastwordsbeforearchichoice . yinyang
ybp = "573277278320683859604837" # 24 digits of yellowblue
m = "6108766549978798108108736759668"
lw = "lastwordsbeforearchichoice"

for yy in yy_variants:
    for sep in ["", " ", ".", ":", "-"]:
        cands.append(f"{ybp}{sep}{m}{sep}{lw}{sep}{yy}")
        cands.append(f"yellowblueprimes{sep}{m}{sep}{lw}{sep}{yy}")

print(f"Probando {len(cands)} candidatos contra los 4 oráculos...")
hits = 0
for c in cands:
    if check(c): hits += 1
    if isinstance(c, str):
        h = hashlib.sha256(c.encode('utf-8')).hexdigest()
        if check(h): hits += 1

print(f"Evaluación finalizada. Hits: {hits}")

