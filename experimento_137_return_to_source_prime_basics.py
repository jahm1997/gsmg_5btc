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

phrases = [
    # Instrucciones exactas del monologo
    "returntothesourcecodes",
    "return to the source codes",
    "reinsertingtheprimebasics",
    "reinserting the prime basics",
    "returntothesourcecodesreinsertingtheprimebasics",
    "return to the source codes reinserting the prime basics",
    "primebasics",
    "prime basics",
    "theprimebasics",
    "sourcecodes",
    "source codes",
    "thesourcecodes",
    "returntothesource",
    "return to the source",
    "disseminationofthecode",
    "cataclysmicsystemcrash",
    "cataclysmic system crash",
    "thefunctionoftheone",
    "the function of the one",
    
    # Eleccion de puertas del Arquitecto
    "thedoortoyourright",
    "thedoortoyourleft",
    "doortoyourright",
    "doortoyourleft",
    "rightdoor",
    "leftdoor",
    "door to your right",
    "door to your left",
    
    # Combinacion con theone
    "theonereturntothesourcecodes",
    "returntothesourcecodestheone",
    "reinsertingtheprimebasicstheone",
    "theonereturn",
]

print("--- EXPERIMENTO 137: RETURN TO THE SOURCE CODES / PRIME BASICS ---")
print(f"Total frases: {len(phrases)}")

hits = 0
for p in phrases:
    if test_key("salph_inner", salt_salph, ct_salph, p, f"raw_{p[:20]}"): hits += 1
    if test_key("p32", salt_p32, ct_p32, p, f"raw_{p[:20]}"): hits += 1
    
    sha_p = hashlib.sha256(p.encode()).hexdigest()
    if test_key("salph_inner", salt_salph, ct_salph, sha_p, f"sha256_{p[:20]}"): hits += 1
    if test_key("p32", salt_p32, ct_p32, sha_p, f"sha256_{p[:20]}"): hits += 1

# En Cosmic como lastwordsbeforearchichoice:
msl = "6108766549978798108108736759668"
ybp = "23711131723"
for lw in ["returntothesourcecodes", "reinsertingtheprimebasics", "returntothesource"]:
    for yy in ["yinyang", "yingyang", "halfandbetterhalf"]:
        for sep in ["", " "]:
            combo = f"{ybp}{sep}{msl}{sep}{lw}{sep}{yy}"
            if test_key("cosmic", salt_cosmic, ct_cosmic, combo, f"cosmic_{combo[:30]}"): hits += 1
            sha_combo = hashlib.sha256(combo.encode()).hexdigest()
            if test_key("cosmic", salt_cosmic, ct_cosmic, sha_combo, f"sha_cosmic_{combo[:30]}"): hits += 1

print(f"\nAciertos totales en Exp 137: {hits}")

