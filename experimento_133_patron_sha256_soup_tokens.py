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

# Valores reales de los tokens decodificados de SalPhaseIon:
token_values = {
    'msl': '6108766549978798108108736759668',
    'lw_one': 'theone',
    'lw_ciao': 'ciaobella',
    'tp': 'thispassword',
    'enter': 'enter',
    'cmd_hash': 'HASHTHETEXT',
    'cmd_flower': 'theflowerblossomsthroughwhatseemstobeaconcretesurface',
    'ans_seed': 'theseedisplanted',
    'poem_rose': 'rosesarewhitebutoftenred',
    'hush': 'hushhush',
}

# 1. Probar combinaciones de valores en orden de la sopa
# Sopa orden: matrixsumlist -> lastwords -> thispassword -> [ourfirsthint...] -> salph_inner (enter) -> anstoo
ordered_combos = [
    # Secuencia natural de la sopa
    "6108766549978798108108736759668theonethispasswordenter",
    "6108766549978798108108736759668ciaobellathispasswordenter",
    "6108766549978798108108736759668theonethispassword",
    "6108766549978798108108736759668ciaobellathispassword",
    "theone6108766549978798108108736759668thispassword",
    "thispasswordenter",
    "enterthispassword",
    "ourfirsthintisyourlastcommandenter",
    "ourfirsthintisyourlastcommandanstoo",
    "thispasswordourfirsthintisyourlastcommandenteranstoo",
    "thispasswordenteranstoo",
]

# 2. Bits de dbbi (11 bytes: 950386000ceb9a410055a0) y no-primos (30 letras: difhihaihhhhhfafdhffdffdifffia)
bits_dbbi_hex = "950386000ceb9a410055a0"
non_primes_dbbi = "difhihaihhhhhfafdhffdffdifffia"
ordered_combos.extend([
    bits_dbbi_hex,
    non_primes_dbbi,
    f"{bits_dbbi_hex}enter",
    f"{non_primes_dbbi}enter",
    f"6108766549978798108108736759668{bits_dbbi_hex}",
    f"{bits_dbbi_hex}6108766549978798108108736759668",
    f"{bits_dbbi_hex}{non_primes_dbbi}",
])

candidates = []
for oc in ordered_combos:
    # directo
    candidates.append((oc, f"raw_{oc[:20]}"))
    # sha256 hex (el patron universal del puzzle)
    sha_oc = hashlib.sha256(oc.encode()).hexdigest()
    candidates.append((sha_oc, f"sha256_{oc[:20]}"))
    # sha256 bytes
    candidates.append((bytes.fromhex(sha_oc), f"sha_bytes_{oc[:20]}"))

# 3. Permutaciones de 3 y 4 elementos de los tokens principales de la sopa
sub_tokens = ['6108766549978798108108736759668', 'theone', 'thispassword', 'enter']
for r in [2, 3, 4]:
    for p in itertools.permutations(sub_tokens, r):
        s = "".join(p)
        sha_s = hashlib.sha256(s.encode()).hexdigest()
        candidates.append((sha_s, f"perm_{r}_{s[:15]}"))

print(f"--- EXPERIMENTO 133: EL PATRON DE CONCATENACION DE FASE (SHA-256 HEX) ---")
print(f"Total candidatos generados: {len(candidates)}")

hits = 0
for cand, desc in candidates:
    if test_key("salph_inner", salt_salph, ct_salph, cand, desc): hits += 1
    if test_key("p32", salt_p32, ct_p32, cand, desc): hits += 1

print(f"\nAciertos totales en salph_inner y p32_trailing: {hits}")

