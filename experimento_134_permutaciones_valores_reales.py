import hashlib
import binascii
import base64
import itertools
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

def test_target(target_name, salt, ct, key_candidate, desc=""):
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

# Banco de valores reales
V_MSL = "6108766549978798108108736759668"
V_LW = "theone"
V_LW2 = "ciaobella"
V_TP = "thispassword"
V_ENT = "enter"
V_CMD = "HASHTHETEXT"
V_HINT = "theflowerblossomsthroughwhatseemstobeaconcretesurface"
V_YBP = "23711131723"
V_YBP2 = "519"

# Conjuntos de tokens a permutar
tokens_set1 = [V_MSL, V_LW, V_TP, V_ENT]
tokens_set2 = [V_MSL, V_LW2, V_TP, V_ENT]
tokens_set3 = [V_YBP, V_MSL, V_LW, V_TP]
tokens_set4 = [V_YBP, V_MSL, V_LW, "yinyang"]

candidates = []

for tset in [tokens_set1, tokens_set2, tokens_set3, tokens_set4]:
    # Permutaciones de 3 y 4 elementos
    for r in [3, 4]:
        for p in itertools.permutations(tset, r):
            # Concatenacion sin separador
            s1 = "".join(p)
            sha1 = hashlib.sha256(s1.encode()).hexdigest()
            candidates.append((sha1, f"sha_{s1[:15]}"))
            candidates.append((s1, f"raw_{s1[:15]}"))
            
            # Con separador punto
            s2 = ".".join(p)
            sha2 = hashlib.sha256(s2.encode()).hexdigest()
            candidates.append((sha2, f"sha_dot_{s2[:15]}"))
            
            # Con separador espacio
            s3 = " ".join(p)
            sha3 = hashlib.sha256(s3.encode()).hexdigest()
            candidates.append((sha3, f"sha_sp_{s3[:15]}"))

print(f"Total candidatos de Experimento 134: {len(candidates)}")

hits = 0
for cand, desc in candidates:
    # Probar en salph_inner
    if test_target("salph_inner", salt_salph, ct_salph, cand, desc): hits += 1
    # Probar en cosmic
    if test_target("cosmic", salt_cosmic, ct_cosmic, cand, desc): hits += 1

print(f"\nAciertos totales en salph_inner y cosmic: {hits}")

