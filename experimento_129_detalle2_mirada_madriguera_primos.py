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
            print(f"[{target_name}] KDF={kdf} | Ratio={ratio:.2f} | Key='{key_candidate[:40]}' | Desc={desc}")
            if ratio > 0.65:
                print(f"*** CRACK REAL EN [{target_name}] ***")
                print(f"  Plaintext: {repr(pt_un)}")
                return True
        except:
            pass
    return False

# Primos exactos obtenidos de la espiral real de Phase 0:
# Yellow primes: 71, 79, 151, 167, 191 (sum = 659)
# Blue primes: 7, 31 (sum = 38)
# Yellow indices all: 39, 71, 79, 119, 143, 151, 167, 175, 191 (sum = 1135)
# Blue indices all: 7, 15, 22, 31, 48, 55, 60, 63, 88, 95, 102, 111, 128, 135, 159, 183 (sum = 1302)

ybp_candidates = [
    # Solo primos de la espiral real
    "7179151167191731",
    "7179151167191317",
    "7317179151167191",
    "65938",
    "38659",
    "yellow659blue38",
    "yellow7179151167191blue731",
    "659",
    "38",
    "79", # la celda exacta hacia donde mira el conejo (7, 12)
    "7931",
    "797",
    "11351302",
    "1135",
    "1302",
    "yellow1135blue1302",
    
    # La mirada del conejo (de 7,6 a 7,12)
    "79",
    "hole(7,12)",
    "rabbithole79",
    "lookingat79",
    "lookat79",
    "hole79",
]

print("--- DETALLE 2: LA MIRADA, LA MADRIGUERA Y LOS PRIMOS REALES DE LA ESPIRAL ---")
print(f"Total candidatos YBP: {len(ybp_candidates)}")

hits = 0

# 1. Probar directo en salph_inner y p32_trailing
for y in ybp_candidates:
    if test_key("salph_inner", salt_salph, ct_salph, y, f"raw_{y}"): hits += 1
    if test_key("p32", salt_p32, ct_p32, y, f"raw_{y}"): hits += 1
    sha_y = hashlib.sha256(y.encode()).hexdigest()
    if test_key("salph_inner", salt_salph, ct_salph, sha_y, f"sha_{y}"): hits += 1
    if test_key("p32", salt_p32, ct_p32, sha_y, f"sha_{y}"): hits += 1

# 2. Probar en Cosmic con los 4 ingredientes
msl = "6108766549978798108108736759668"
for ybp in ybp_candidates:
    for lw in ["theone", "ciaobella"]:
        for yy in ["yinyang", "yingyang", "halfandbetterhalf", "79", "WNWWWWWWNNNNNN"]:
            for sep in ["", " "]:
                combo = f"{ybp}{sep}{msl}{sep}{lw}{sep}{yy}"
                if test_key("cosmic", salt_cosmic, ct_cosmic, combo, f"cosmic_{combo[:30]}"): hits += 1
                sha_combo = hashlib.sha256(combo.encode()).hexdigest()
                if test_key("cosmic", salt_cosmic, ct_cosmic, sha_combo, f"sha_cosmic_{combo[:30]}"): hits += 1

print(f"\nAciertos totales en Detalle 2: {hits}")

