import hashlib
import binascii
import base64
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\ct_salphaseion.txt', 'rb') as f:
    salph_raw = base64.b64decode(f.read().strip())
salt_salph = salph_raw[8:16]
ct_salph = salph_raw[16:]

with open(r'c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc\ct_p32_trailing.txt', 'rb') as f:
    p32_raw = base64.b64decode(f.read().strip())
salt_p32 = p32_raw[8:16]
ct_p32 = p32_raw[16:]

def test_key(cand, desc=""):
    for name, salt, ct in [("salph_inner", salt_salph, ct_salph), ("p32", salt_p32, ct_p32)]:
        for kdf in ['md5', 'sha256']:
            d = b''
            d_i = b''
            b_cand = cand if isinstance(cand, bytes) else cand.encode('utf-8', errors='ignore')
            while len(d) < 48:
                h = hashlib.md5() if kdf == 'md5' else hashlib.sha256()
                h.update(d_i + b_cand + salt)
                d_i = h.digest()
                d += d_i
            k = d[:32]
            iv = d[32:48]
            cipher = AES.new(k, AES.MODE_CBC, iv)
            try:
                pt = cipher.decrypt(ct)
                pt_un = unpad(pt, AES.block_size)
                printable = sum(1 for b in pt_un if 32 <= b <= 126 or b in (10, 13))
                ratio = printable / len(pt_un)
                if ratio > 0.65:
                    print(f"*** HIT! {name} | KDF={kdf} | Ratio={ratio:.2f} | Key='{cand}' | Desc={desc}")
                    print(f"Plaintext: {repr(pt_un)}")
                    return True
            except:
                pass
    return False

variants = [
    # Espaciado y puntuacion de la frase del soup
    "our first hint is your last command",
    "our first hint is your last command.",
    "four first hint is your last command",
    "four first hint is your last command.",
    "ourfirsthintisyourlastcommand",
    "fourfirsthintisyourlastcommand",
    "our first hint is your last command enter",
    "four first hint is your last command enter",
    "this password our first hint is your last command",
    "thispasswordourfirsthintisyourlastcommand",
    "this password",
    "thispassword",
    
    # anstoo
    "anstoo",
    "ans too",
    "answer too",
    "answertoo",
    "ans too enter",
    
    # combinaciones de soup en orden
    "thispassword our first hint is your last command",
    "thispassword enter anstoo",
    "thispasswordenteranstoo",
    
    # sha antes
    # Si la instruccion es literal sha256(...)
]

# Agregar versiones sha256 y md5 (hex y bytes)
cands = []
for v in variants:
    cands.append((v, "raw"))
    cands.append((v.upper(), "upper"))
    cands.append((v.title(), "title"))
    h256 = hashlib.sha256(v.encode()).hexdigest()
    cands.append((h256, "sha256_hex"))
    cands.append((bytes.fromhex(h256), "sha256_bytes"))
    hmd5 = hashlib.md5(v.encode()).hexdigest()
    cands.append((hmd5, "md5_hex"))

print(f"Probando {len(cands)} candidatos con espacios y variaciones...")
hits = 0
for cand, desc in cands:
    if test_key(cand, desc):
        hits += 1

print(f"Aciertos: {hits}")

