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

# Banco exhaustivo de frases sobre la postura y anatomia del conejo
rabbit_anatomy_terms = [
    # Nombres basicos
    "whiterabbit", "thewhiterabbit", "white rabbit", "the white rabbit",
    "rabbit", "bunny", "hare",
    
    # Postura y direccion
    "facingright", "lookingright", "lookingeast", "lookright", "look east",
    "crouchingrabbit", "sittingrabbit", "crouching", "sitting",
    "standingears", "longears", "twoears", "uprightears",
    
    # Anatomia especifica
    "rabbitseye", "eyeoftherabbit", "theeyeoftherabbit", "eye", "theeye",
    "blackeye", "redeye", "whiteeye", "oneeye",
    "snout", "nose", "paw", "paws", "twopaws",
    "cottontail", "tail", "whitetail",
    
    # Frases iconicas
    "followthewhiterabbit", "follow the white rabbit",
    "followthewhiterabbit.", "follow the white rabbit.",
    "wakeupneo", "wake up neo",
    "downtherabbithole", "down the rabbit hole",
    "therabbithole", "the rabbit hole",
    "rabbithole",
    "rabbitsnest", "the rabbits nest", "therabbitsnest",
    "therabbitsnestmaycontainawholelotmore",
    "the rabbits nest may contain a whole lot more",
    "rabbitsnestmaycontainawholelotmore",
    "infrontofyoureyes", "in front of your eyes",
    "itsinfrontofyoureyes", "it is in front of your eyes",
    "isinfrontofyoureyes",
    "rabbitinthedark", "white rabbit in the dark",
    "rabbitinthenest", "bunnyinthenest",
    
    # Coordenadas de la anatomia (fila 6-7, col 6-8 en el tablero, o 10x13)
    "10x13", "13x10", "130bits",
    "eye(7,6)", "eye76", "paw(7,4)", "paw74",
    "fefefe", "#fefefe", "0xfefefe",
]

print(f"--- DETALLE 1: LA POSTURA Y ANATOMIA DEL CONEJO ---")
print(f"Total terminos: {len(rabbit_anatomy_terms)}")

hits = 0

# 1. Probar en salph_inner y p32_trailing
for t in rabbit_anatomy_terms:
    # raw
    if test_key("salph_inner", salt_salph, ct_salph, t, f"raw_{t}"): hits += 1
    if test_key("p32", salt_p32, ct_p32, t, f"raw_{t}"): hits += 1
    
    # sha256 hex
    sha_t = hashlib.sha256(t.encode()).hexdigest()
    if test_key("salph_inner", salt_salph, ct_salph, sha_t, f"sha256_{t}"): hits += 1
    if test_key("p32", salt_p32, ct_p32, sha_t, f"sha256_{t}"): hits += 1

# 2. Probar como 4to ingrediente en Cosmic
msl = "6108766549978798108108736759668"
for ybp in ["23711131723", "519", "0xF73D92"]:
    for lw in ["theone", "ciaobella"]:
        for t in rabbit_anatomy_terms:
            for sep in ["", " "]:
                combo = f"{ybp}{sep}{msl}{sep}{lw}{sep}{t}"
                if test_key("cosmic", salt_cosmic, ct_cosmic, combo, f"cosmic_{combo[:30]}"): hits += 1
                sha_combo = hashlib.sha256(combo.encode()).hexdigest()
                if test_key("cosmic", salt_cosmic, ct_cosmic, sha_combo, f"sha_cosmic_{combo[:30]}"): hits += 1

print(f"\nAciertos totales en Detalle 1: {hits}")

