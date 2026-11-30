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

# A: Primeras pistas / Ultimos comandos
group_A = [
    "theseedisplanted",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "Roses are White but often Red.",
    "rosesarewhitebutoftenred",
    "Yellow has a number and so does Blue.",
    "Go back to the first puzzle piece without further ado.",
    "gobacktothefirstpuzzlepiecewithoutfurtherado",
    "It might have shown you only one door, beware that the rabbits nest may contain a whole lot more.",
    "bewarethattherabbitsnestmaycontainawholelotmore",
    "therabbitsnestmaycontainawholelotmore",
    "rabbitsnest",
    "Hush hush.",
    "hushhush",
    "HASHTHETEXT",
    "hashthetext",
    "followthewhiterabbit",
    "5ac407837447fba24ba2802e4d1e9aecb4580aa29fef1088cc387c180b746f75", # hash #225
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
    "89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32",
]

# B: Respuestas / Tokens
group_B = [
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "causality",
    "jacquefresco",
    "giveitjustonesecond",
    "heisenbergsuncertaintyprinciple",
    "THEMATRIXHASYOU",
    "thematrixhasyou",
    "HALFANDBETTERHALF",
    "halfandbetterhalf",
    "theone",
    "ciaobella",
    "thispassword",
    "enter",
    "ans",
    "anstoo",
    "answer",
    "answertoo",
]

candidates = []

for a in group_A:
    for b in group_B:
        # 1. Concatenacion directa A + B
        combo1 = f"{a}{b}"
        candidates.append((combo1, f"raw_{a[:10]}_{b[:10]}"))
        # 2. SHA-256 de A + B
        sha_combo1 = hashlib.sha256(combo1.encode()).hexdigest()
        candidates.append((sha_combo1, f"sha_{a[:10]}_{b[:10]}"))
        
        # 3. sha256(A) + sha256(B)
        sha_a = hashlib.sha256(a.encode()).hexdigest()
        sha_b = hashlib.sha256(b.encode()).hexdigest()
        combo2 = f"{sha_a}{sha_b}"
        candidates.append((combo2, f"shasha_{a[:10]}_{b[:10]}"))
        # sha256 del combo2
        candidates.append((hashlib.sha256(combo2.encode()).hexdigest(), f"dsha_{a[:10]}_{b[:10]}"))

print(f"--- EXPERIMENTO 139: BATERIA DUAL A + B (FIRST HINT x ANS/CMD) ---")
print(f"Total candidatos: {len(candidates)}")

hits = 0
for cand, desc in candidates:
    if test_key("salph_inner", salt_salph, ct_salph, cand, desc): hits += 1
    if test_key("p32", salt_p32, ct_p32, cand, desc): hits += 1

print(f"\nAciertos totales en Exp 139: {hits}")

