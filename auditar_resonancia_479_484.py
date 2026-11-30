import json
import base64
import hashlib
from Crypto.Cipher import AES

with open('bloques_salphaseion.json', 'r') as f:
    bloques = json.load(f)

dbbi = bloques['dbbi']
faed = bloques['faed']
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

def tokenize_vic(s, esc1='g', esc2='i'):
    toks = []
    i = 0
    while i < len(s):
        if s[i] in (esc1, esc2):
            if i + 1 < len(s):
                toks.append(s[i:i+2])
                i += 2
            else:
                return toks, 1
        else:
            toks.append(s[i])
            i += 1
    return toks, 0

opciones = []
for i in range(91):
    d = ord(dbbi[i]) - ord('a')
    m = ord(M91[i].lower()) - ord('a')
    opts = sorted(list({chr(ord('a') + (d + 9*k - m) % 26) for k in (0, 1, 2)}))
    opciones.append(opts)

col0 = "".join(o[0] for o in opciones)

faed_nums = [ord(c) - ord('a') for c in faed]
dbbi_nums = [ord(c) - ord('a') for c in dbbi]
col0_nums = [ord(c) - ord('a') for c in col0]

ops = {
    "faed + dbbi (0..8) mod 9": "".join(chr(ord('a') + (faed_nums[i] + dbbi_nums[i % 91]) % 9) for i in range(570)),
    "faed - dbbi (0..8) mod 9": "".join(chr(ord('a') + (faed_nums[i] - dbbi_nums[i % 91]) % 9) for i in range(570)),
    "faed + col0 (0..8) mod 9": "".join(chr(ord('a') + (faed_nums[i] + col0_nums[i % 91]) % 9) for i in range(570)),
    "faed - col0 (0..8) mod 9": "".join(chr(ord('a') + (faed_nums[i] - col0_nums[i % 91]) % 9) for i in range(570)),
}

for label, s in ops.items():
    t, r = tokenize_vic(s, 'g', 'i')
    print(f"{label:28s} -> Tokens={len(t)}, Resto={r}, Escapesconsumidos={570 - len(t)}")

# Probar los valores numericos y cadenas de col0 / s_479 / s_484 contra los 3 candados!
candados = {}
for fname, cname in [('ct_salphaseion.txt', 'salph_inner'), ('ct_p32_trailing.txt', 'p32_trailing'), ('ct_cosmic.txt', 'ct_cosmic')]:
    with open(fname, 'rb') as f:
        candados[cname] = base64.b64decode(f.read().strip())

SECP256K1_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141

def try_decrypt_all(ct_raw, pwd):
    salt = ct_raw[8:16]
    ct = ct_raw[16:]
    pwd_bytes = pwd.encode('utf-8') if isinstance(pwd, str) else pwd
    for hname in ['sha256', 'md5']:
        d = b''
        d_i = b''
        while len(d) < 48:
            h = hashlib.new(hname)
            h.update(d_i + pwd_bytes + salt)
            d_i = h.digest()
            d += d_i
        cipher = AES.new(d[:32], AES.MODE_CBC, d[32:48])
        try:
            pt = cipher.decrypt(ct)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                pt_clean = pt[:-pad]
                printable = sum(1 for b in pt_clean if 32 <= b <= 126 or b in (10, 13))
                if len(pt_clean) > 0 and printable / len(pt_clean) >= 0.85:
                    return ("ASCII", hname, pt_clean.decode('utf-8', errors='ignore'))
                if len(pt_clean) == 64:
                    k1 = int.from_bytes(pt_clean[:32], 'big')
                    k2 = int.from_bytes(pt_clean[32:], 'big')
                    if 0 < k1 < SECP256K1_N and 0 < k2 < SECP256K1_N:
                        return ("RAW_KEYS", hname, pt_clean.hex())
        except:
            pass
    return None

candidatos_479_484 = [
    col0,
    ops["faed + dbbi (0..8) mod 9"],
    ops["faed + col0 (0..8) mod 9"],
    ops["faed - dbbi (0..8) mod 9"],
    ops["faed - col0 (0..8) mod 9"],
    "479484",
    "484479",
    "479 484",
    "479_484",
    "476479470484",
    "72436479484",
    "fead",
    "faedfead",
    "feadfaed",
]

# Tambien en la Receta Maestra de ct_cosmic: donde yinyang sea '479484' o 'fead' o col0 o '72436'
msl = "6108766549978798108108736759668"
for ybp in ["479484", "484479", "963"]:
    for lw in ["ciaobellao", "aproblem", "problem", "lastwordsbeforearchichoice"]:
        for yy in ["479484", "484479", "476484", "479470", "72436", "43672", "fead", "faed", col0, dbbi]:
            for sep in ["", " ", "_"]:
                candidatos_479_484.append(f"{ybp}{sep}{msl}{sep}{lw}{sep}{yy}")

print(f"\nProbando {len(candidatos_479_484)} candidatos derivados de la resonancia 479/484...")
hits = 0
for cname, ct_raw in candados.items():
    for pwd in candidatos_479_484:
        res = try_decrypt_all(ct_raw, pwd)
        if res:
            hits += 1
            print(f"[!!!] HIT en {cname} con '{pwd[:40]}': {res}")
print(f"Total hits directos: {hits}")

