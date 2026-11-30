"""
Experimento 31: Two-Stage SHA256 sobre salph_inner con la estructura visual exacta
La clave de salph_inner esta entre dos marcadores 'shabef':
'shabef' 'our first hint is your last command' [BLOB] 'shabef' 'anstoo'
Esto significa:
Etapa 1: SHA256(instruccion / poema / pistas visuales)
Etapa 2: SHA256(Etapa 1 + anstoo) o SHA256(Etapa 1) como clave directa
Probemos sistematicamente:
- El poema 2020: 'Roses are White but often Red...'
- 'ourfirsthintisyourlastcommand'
- 'yellowhasanumberandsodoesblue'
- 'gobacktothefirstpuzzlepiecewithoutfurtherado'
- 'itmighthaveshownyouonlyonedoor'
- 'bewarethattherabbitsnestmaycontainawholelotmore'
- 'hushhush'
- 'theseedisplanted'
- 'gsmg.io/theseedisplanted'
- 'yinyang' / 'yingyang'
- 'salvation' / 'salphaseion'
- Las 24 celdas de color y los 11 primos 8k+7
"""
import base64
import hashlib
from pathlib import Path
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = Path(__file__).resolve().parent

b64 = "".join((BASE_DIR / "ct_salphaseion.txt").read_text(encoding="utf-8").split())
raw = base64.b64decode(b64)
SALT = raw[8:16]
CT   = raw[16:]

def evp_sha256(pw: bytes, salt: bytes):
    d1 = hashlib.sha256(pw + salt).digest()
    d2 = hashlib.sha256(d1 + pw + salt).digest()
    return d1, d2[:16]

def evp_md5(pw: bytes, salt: bytes):
    d1 = hashlib.md5(pw + salt).digest()
    d2 = hashlib.md5(d1 + pw + salt).digest()
    d3 = hashlib.md5(d2 + pw + salt).digest()
    return d1 + d2, d3

def check_pt(pt: bytes):
    pr = sum(1 for b in pt if 32 <= b <= 126 or b in (9, 10, 13)) / len(pt)
    if pr >= 0.70 or b"Salted__" in pt or any(w in pt.lower() for w in [b"salvat", b"ying", b"yang", b"key", b"bitcoin", b"half"]):
        return True
    return False

def test_cand(pw: bytes, desc: str):
    for kdf_name, kdf in [("sha256", evp_sha256), ("md5", evp_md5)]:
        k, iv = kdf(pw, SALT)
        dec = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
        last = dec.update(CT[-32:]) + dec.finalize()
        pad = last[-1]
        if 1 <= pad <= 16 and last[-pad:] == bytes([pad]) * pad:
            full = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
            pt = (full.update(CT) + full.finalize())[:-pad]
            if check_pt(pt):
                print(f"[¡¡¡HIT EN SALPH_INNER!!!] ({desc} | {kdf_name}): {pt}")
                return True
    return False

# Base strings
seeds = [
    "rosesarewhitebutoftenred",
    "yellowhasanumberandsodoesblue",
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "itmighthaveshownyouonlyonedoor",
    "bewarethattherabbitsnestmaycontainawholelotmore",
    "hushhush",
    "rosesarewhitebutoftenredyellowhasanumberandsodoesbluegobacktothefirstpuzzlepiecewithoutfurtheradoitmighthaveshownyouonlyonedoorbewarethattherabbitsnestmaycontainawholelotmorehushhush",
    "ourfirsthintisyourlastcommand",
    "fourfirsthintisyourlastcommand",
    "firsthintisyourlastcommand",
    "theseedisplanted",
    "gsmg.io/theseedisplanted",
    "enter",
    "thispassword",
    "enterthispassword",
    "salvation",
    "salphaseion",
    "salphation",
    "233147127",
    "77179103151167191",
    "BYYYBBBYBBB",
    "byyybbbybbb",
    "6108766549978798108108736759668",
    "104", "64", "127", "86", "172",
    "fefefe", "101010"
]

hits = 0
tested = 0

print(f"Probando Two-Stage SHA256 con {len(seeds)} semillas base...")

for s in seeds:
    b_s = s.encode()
    # Direct
    tested += 1
    if test_cand(b_s, f"direct_{s[:20]}"): hits += 1
    
    # Stage 1: SHA256 raw bytes or hex
    h1_raw = hashlib.sha256(b_s).digest()
    h1_hex = hashlib.sha256(b_s).hexdigest().encode()
    
    tested += 2
    if test_cand(h1_raw, f"h1_raw_{s[:20]}"): hits += 1
    if test_cand(h1_hex, f"h1_hex_{s[:20]}"): hits += 1
    
    # Stage 2: SHA256(h1 + anstoo) o SHA256(anstoo + h1)
    for ans in [b"anstoo", b"ans too", b""]:
        h2_a = hashlib.sha256(h1_hex + ans).hexdigest().encode()
        h2_b = hashlib.sha256(ans + h1_hex).hexdigest().encode()
        h2_c = hashlib.sha256(h1_raw + ans).hexdigest().encode()
        tested += 3
        if test_cand(h2_a, f"h2_a_{s[:15]}"): hits += 1
        if test_cand(h2_b, f"h2_b_{s[:15]}"): hits += 1
        if test_cand(h2_c, f"h2_c_{s[:15]}"): hits += 1
        
        # Con enter
        h2_enter = hashlib.sha256(b"enter" + h1_hex + ans).hexdigest().encode()
        tested += 1
        if test_cand(h2_enter, f"h2_enter_{s[:15]}"): hits += 1

print(f"Experimento 31 terminado. Probados {tested} caminos. Hits: {hits}")

