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

def test_oracle(name, salt, ct, key_candidate, desc=""):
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
            print(f"[{name}] KDF={kdf} | Ratio={ratio:.2f} | Key='{key_candidate}' | Desc={desc}")
            if ratio > 0.60:
                print(f"*** HIT EN [{name}] ***")
                print(f"  Plaintext: {repr(pt_un)}")
                return True
        except:
            pass
    return False

# Lista de terminos conceptuales y matematicos del patron W N 6W 6N
terms = [
    # Secuencias literales
    "WNWWWWWWNNNNNN",
    "wnwwwwwwnnnnnn",
    "01000000111111",
    "10111111000000",
    "103f",
    "0x103f",
    "4159",
    "0x4159",
    "16383",
    "63",
    "1166",
    "1,1,6,6",
    
    # I Ching y Yin-Yang
    "qiankun",
    "chienkun",
    "qian",
    "kun",
    "taiji",
    "taijitu",
    "yinyang",
    "yingyang",
    "yin yang",
    "ying yang",
    "thecreative",
    "thereceptive",
    "creative",
    "receptive",
    "heavenearth",
    "earthheaven",
    "heaven and earth",
    "sixandsix",
    "6and6",
    "sevenandseven",
    "7and7",
    "sevens",
    "seven",
    
    # Cosas en la cara de uno (in front of your eyes)
    "diagonal",
    "thediagonal",
    "maindiagonal",
    "halfandbetterhalf",
    "half",
    "betterhalf",
]

# Probar terminos directos y con sha256 en salph_inner y p32_trailing
print("Probando terminos de la diagonal contra salph_inner y p32_trailing...")
hits = 0
for t in terms:
    if test_oracle("salph_inner", salt_salph, ct_salph, t, f"raw_{t}"): hits += 1
    if test_oracle("p32", salt_p32, ct_p32, t, f"raw_{t}"): hits += 1
    
    sha_t = hashlib.sha256(t.encode()).hexdigest()
    if test_oracle("salph_inner", salt_salph, ct_salph, sha_t, f"sha256_{t}"): hits += 1
    if test_oracle("p32", salt_p32, ct_p32, sha_t, f"sha256_{t}"): hits += 1

# Tambien probar en Cosmic combinando los 4 ingredientes
# yellowblueprimes (ej: 23711131723 o 519) + matrixsumlist + theone + <termino>
print("\nProbando en Cosmic con los 4 ingredientes...")
msl = "6108766549978798108108736759668"
for ybp in ["23711131723", "519", "0xF73D92", "yellowblueprimes"]:
    for lw in ["theone", "ciaobella"]:
        for t in terms:
            for sep in ["", " "]:
                combo = f"{ybp}{sep}{msl}{sep}{lw}{sep}{t}"
                # directo y sha256
                if test_oracle("cosmic", salt_cosmic, ct_cosmic, combo, f"cosmic_{combo[:30]}"): hits += 1
                sha_combo = hashlib.sha256(combo.encode()).hexdigest()
                if test_oracle("cosmic", salt_cosmic, ct_cosmic, sha_combo, f"sha_cosmic_{combo[:30]}"): hits += 1

print(f"\nTotal aciertos: {hits}")

