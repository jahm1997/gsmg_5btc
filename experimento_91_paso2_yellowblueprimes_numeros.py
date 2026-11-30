import hashlib
import base64
import os
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

def load_oracle(filename):
    path = os.path.join(BASE_DIR, filename)
    with open(path, "rb") as f:
        data = f.read().strip()
    if data.startswith(b"Salted__"):
        return data
    try:
        decoded = base64.b64decode(data)
        if decoded.startswith(b"Salted__"):
            return decoded
    except Exception:
        pass
    return data

salph_ct = load_oracle("ct_salphaseion.txt")
p32_ct = load_oracle("ct_p32_trailing.txt")
cosmic_ct = load_oracle("ct_cosmic.txt")

def evp_bytes_to_key(passphrase: bytes, salt: bytes, key_len=32, iv_len=16, md="md5"):
    digest = hashlib.md5 if md == "md5" else hashlib.sha256
    dtmp = b""
    key_iv = b""
    while len(key_iv) < (key_len + iv_len):
        h = digest()
        if dtmp:
            h.update(dtmp)
        h.update(passphrase)
        h.update(salt)
        dtmp = h.digest()
        key_iv += dtmp
    return key_iv[:key_len], key_iv[key_len:key_len + iv_len]

def try_decrypt(oracle_ct, passphrase_bytes, name=""):
    salt = oracle_ct[8:16]
    ciphertext = oracle_ct[16:]
    for md in ["md5", "sha256"]:
        key, iv = evp_bytes_to_key(passphrase_bytes, salt, 32, 16, md)
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        decryptor = cipher.decryptor()
        try:
            pt = decryptor.update(ciphertext) + decryptor.finalize()
            pad = pt[-1]
            if 1 <= pad <= 16:
                if pt[-pad:] == bytes([pad]) * pad:
                    valid_pt = pt[:-pad]
                    printable = sum(1 for b in valid_pt if 32 <= b <= 126 or b in (10, 13))
                    if printable / len(valid_pt) > 0.70:
                        print(f"\n🎉🎉🎉 ¡¡¡BINGO EN {name} (KDF {md})!!! 🎉🎉🎉")
                        print(f"Passphrase: {passphrase_bytes}")
                        print(f"Texto plano ({len(valid_pt)} bytes): {valid_pt}")
                        return True
        except Exception:
            pass
    return False

# Interpretaciones numéricas de "Yellow has a number and so does Blue" + primes:
# 1-based: Yellow primes [5, 19] (sum 24), Blue primes [2, 3, 7, 11, 13, 17, 23] (sum 76)
# 0-based: Yellow primes [17, 23] (sum 40), Blue primes [2, 3, 5, 7, 11, 13, 19] (sum 60)
# Total counts: Yellow = 9, Blue = 15
ybp_candidates = [
    # Sumas de primos:
    "2476",
    "7624",
    "24 76",
    "76 24",
    "24-76",
    "76-24",
    "4060",
    "6040",
    "100",
    # Conteo puro de celdas:
    "915",
    "159",
    "9 15",
    "15 9",
    "9-15",
    "15-9",
    # Primos concatenados:
    "51923711131723",
    "23711131723519",
    "519",
    "23711131723",
    "17232357111319",
    # Nombres literales:
    "yellow9blue15",
    "yellow24blue76",
    "yellow519blue23711131723",
    # Secuencia binaria canónica (8k+7):
    "BBBYBBBYBBY",
    "bbbybbbybby",
    "0x776",
    "776",
    "1910"
]

msl_candidates = [
    "6108766549978798108108736759668",
    "610876654997879 8108108736759668",
    "610876654997879",
    "8108108736759668"
]

lw_candidates = [
    "ciaobella",
    "theone",
    "ciaobellao",
    "wontgiveaway",
    "hushhush"
]

yinyang_candidates = [
    # Conceptos clave
    "yinyang",
    "yingyang",
    "yin yang",
    "ying yang",
    "theseedisplanted",
    "puzzlepiece",
    "halfandbetterhalf",
    "half",
    "betterhalf",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "thematrixhasyou",
    "causality",
    "freewill",
    "peertopeer",
    "p2p",
    "8686",
    "86",
    "fefefe"
]

separators = ["", " ", ".", "-"]

print(f"[*] Probando PASO 2: 'Yellow has a number and so does Blue'...")
print(f"    - Candidatos YBP: {len(ybp_candidates)}")
print(f"    - Candidatos MSL: {len(msl_candidates)}")
print(f"    - Candidatos LW: {len(lw_candidates)}")
print(f"    - Candidatos YY: {len(yinyang_candidates)}")

total_tested = 0
hits = 0

for ybp in ybp_candidates:
    # 1. Probar YBP directo contra salph_inner y p32_trailing
    for b in [ybp.encode('utf-8'), hashlib.sha256(ybp.encode('utf-8')).hexdigest().encode('utf-8')]:
        if try_decrypt(salph_ct, b, f"salph_inner [YBP directo: {ybp}]"):
            hits += 1
        if try_decrypt(p32_ct, b, f"p32_trailing [YBP directo: {ybp}]"):
            hits += 1

    # 2. Probar combinación en COSMIC
    for msl in msl_candidates:
        for lw in lw_candidates:
            for yy in yinyang_candidates:
                for sep in separators:
                    cand = f"{ybp}{sep}{msl}{sep}{lw}{sep}{yy}"
                    b = cand.encode('utf-8')
                    total_tested += 1
                    if try_decrypt(cosmic_ct, b, f"cosmic [{cand[:30]}...]"):
                        hits += 1
                    h = hashlib.sha256(b).hexdigest().encode('utf-8')
                    if try_decrypt(cosmic_ct, h, f"cosmic sha256 [{cand[:30]}...]"):
                        hits += 1

print(f"\n[+] Total combinaciones probadas en COSMIC: {total_tested * 4} decrypts.")
print(f"[+] Total hits: {hits}")

