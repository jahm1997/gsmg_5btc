import hashlib
import binascii
import base64
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"
def load_oracle(fn):
    with open(f"{BASE_DIR}\\{fn}", 'rb') as f:
        d = f.read().strip()
    return base64.b64decode(d)

salph_raw = load_oracle("ct_salphaseion.txt")
salt_salph, ct_salph = salph_raw[8:16], salph_raw[16:]

p32_raw = load_oracle("ct_p32_trailing.txt")
salt_p32, ct_p32 = p32_raw[8:16], p32_raw[16:]

cosmic_raw = load_oracle("ct_cosmic.txt")
salt_cosmic, ct_cosmic = cosmic_raw[8:16], cosmic_raw[16:]

def test_key(target_name, salt, ct, key_candidate, desc=""):
    for kdf in ['md5', 'sha256']:
        d = b''
        d_i = b''
        b_cand = key_candidate if isinstance(key_candidate, bytes) else key_candidate.encode('utf-8', errors='ignore')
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
            print(f"[{target_name}] KDF={kdf} | Ratio={ratio:.2f} | Key='{str(key_candidate)[:40]}' | Desc={desc}")
            if ratio > 0.65:
                print(f"*** CRACK REAL EN [{target_name}] ***")
                print(f"  Plaintext: {repr(pt_un)}")
                return True
        except:
            pass
    return False

# Sumas de b en la matriz 7x13 de dbbi:
# Filas: [5, 4, 3, 4, 4, 2, 3] -> '5434423'
# Columnas: [3, 1, 1, 1, 5, 0, 6, 1, 0, 0, 4, 2, 1] -> '3111506100421'
r_sums = "5434423"
c_sums = "3111506100421"
rc_sums = "54344233111506100421"
cr_sums = "31115061004215434423"

# Bits concatenados de b (91 bits):
# R0: 0110101000100
# R1: 1000101000100
# R2: 0000101100000
# R3: 1000101000100
# R4: 0001100000101
# R5: 0000001000010
# R6: 1000001000010
bits_91 = "0110101000100100010100010000001011000001000101000100000110000010100000010000101000001000010"
# 91 bits -> 11 bytes + 3 bits
bytes_11 = bytes([int(bits_91[i:i+8], 2) for i in range(0, 88, 8)]).hex()

candidates = [
    r_sums,
    c_sums,
    rc_sums,
    cr_sums,
    f"{r_sums} {c_sums}",
    bytes_11,
]

print("--- EXPERIMENTO 140: MATRIZ 7x13 DE DBBI Y SUMAS DE B ---")
print(f"Candidatos generados: {len(candidates)}")

hits = 0

# 1. Probar en salph_inner y p32_trailing
for c in candidates:
    if test_key("salph_inner", salt_salph, ct_salph, c, f"raw_{c}"): hits += 1
    if test_key("p32", salt_p32, ct_p32, c, f"raw_{c}"): hits += 1
    sha_c = hashlib.sha256(c.encode()).hexdigest()
    if test_key("salph_inner", salt_salph, ct_salph, sha_c, f"sha_{c}"): hits += 1
    if test_key("p32", salt_p32, ct_p32, sha_c, f"sha_{c}"): hits += 1

# 2. Probar en Cosmic como yellowblueprimes:
msl = "6108766549978798108108736759668"
for ybp in [rc_sums, cr_sums, r_sums, c_sums, bytes_11]:
    for lw in ["theone", "ciaobella"]:
        for yy in ["yinyang", "yingyang", "halfandbetterhalf"]:
            for sep in ["", " "]:
                combo = f"{ybp}{sep}{msl}{sep}{lw}{sep}{yy}"
                if test_key("cosmic", salt_cosmic, ct_cosmic, combo, f"cosmic_{combo[:30]}"): hits += 1
                sha_combo = hashlib.sha256(combo.encode()).hexdigest()
                if test_key("cosmic", salt_cosmic, ct_cosmic, sha_combo, f"sha_cosmic_{combo[:30]}"): hits += 1

print(f"\nAciertos totales en Exp 140: {hits}")

