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
                        print(f"\n🎉🎉🎉 ¡¡¡BINGO HISTÓRICO EN {name} (KDF {md})!!! 🎉🎉🎉")
                        print(f"Passphrase: {passphrase_bytes}")
                        print(f"Texto plano ({len(valid_pt)} bytes): {valid_pt}")
                        return True
        except Exception:
            pass
    return False

tail_64 = "xcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga"

# 1. Transformaciones de tail_64 con FEFEFE / 0xFE / 0x714:
tail_bytes = tail_64.encode('utf-8')
xor_fe = bytes(b ^ 0xFE for b in tail_bytes)
xor_714 = bytes(b ^ (0x07 if i % 2 == 0 else 0x14) for i, b in enumerate(tail_bytes))

# Vigenère con claves de la celda:
def vigenere(text, key, decrypt=True):
    res = []
    k_len = len(key)
    for i, c in enumerate(text):
        if 'a' <= c <= 'z':
            shift = ord(key[i % k_len].lower()) - ord('a')
            if decrypt: shift = -shift
            res.append(chr((ord(c) - ord('a') + shift) % 26 + ord('a')))
        else:
            res.append(c)
    return "".join(res)

vig_fefefe = vigenere(tail_64, "fefefe")
vig_faed = vigenere(tail_64, "faed")
vig_rabbit = vigenere(tail_64, "rabbit")
vig_vic = vigenere(tail_64, "vic")

direct_candidates = [
    # Coordenadas y color de la celda
    "fefefe",
    "#fefefe",
    "0xfefefe",
    "254254254",
    "254",
    "0xfaed",
    "faed",
    "714",
    "0x714",
    "7,4",
    "7 4",
    "74",
    "1812",
    "1812bit",
    # Textos derivados de tail_64
    vig_fefefe,
    vig_faed,
    vig_rabbit,
    vig_vic,
    # Conceptos de Salvación / SalPhaseIon
    "salvation",
    "salvationofzion",
    "thesalvationofzion",
    "salphaseion",
    "salphaselon",
    "feelingofsalvation",
    "thefeelingofsalvation"
]

print("=" * 65)
print("🚀 EJECUTANDO EXPERIMENTO 100: EL CENTENARIO DEL ASESEDIO A GSMG 🚀")
print("=" * 65)
print(f"[*] Evaluando anomalía #FEFEFE, coordenadas (7,4), hex 0x714 y tail_64...")

hits = 0
total_tested = 0

# Test directo contra salph_inner y p32_trailing:
for cand in direct_candidates:
    for v in [cand, cand.lower(), cand.upper()]:
        b = v.encode('utf-8')
        h = hashlib.sha256(b).hexdigest().encode('utf-8')
        h_raw = hashlib.sha256(b).digest()
        for p in [b, h, h_raw]:
            total_tested += 1
            if try_decrypt(salph_ct, p, f"salph_inner [{v[:20]}]"):
                hits += 1
            if try_decrypt(p32_ct, p, f"p32_trailing [{v[:20]}]"):
                hits += 1

# Probar bytes directos de XOR:
for p_bytes in [xor_fe, xor_714, hashlib.sha256(xor_fe).digest(), hashlib.sha256(xor_714).digest()]:
    total_tested += 1
    if try_decrypt(salph_ct, p_bytes, "salph_inner [xor bytes]"):
        hits += 1
    if try_decrypt(p32_ct, p_bytes, "p32_trailing [xor bytes]"):
        hits += 1

# Test en la Ecuación Maestra de COSMIC como 4to ingrediente:
ybp_candidates = ["BBBYBBBYBBY", "bbbybbbybby", "0x776", "776", "1910", "2476", "915"]
msl_candidates = ["6108766549978798108108736759668", "610876654997879 8108108736759668"]
lw_candidates = ["ciaobella", "theone", "ciaobellao"]
separators = ["", " ", ".", "-"]

cosmic_tested = 0
for ybp in ybp_candidates:
    for msl in msl_candidates:
        for lw in lw_candidates:
            for yy in direct_candidates:
                for sep in separators:
                    cand = f"{ybp}{sep}{msl}{sep}{lw}{sep}{yy}"
                    b = cand.encode('utf-8')
                    cosmic_tested += 1
                    if try_decrypt(cosmic_ct, b, f"cosmic [{cand[:25]}...]"):
                        hits += 1
                    h = hashlib.sha256(b).hexdigest().encode('utf-8')
                    if try_decrypt(cosmic_ct, h, f"cosmic sha256 [{cand[:25]}...]"):
                        hits += 1

print(f"\n[+] Pruebas directas ejecutadas: {total_tested * 4} decrypts.")
print(f"[+] Pruebas de Cosmic ejecutadas: {cosmic_tested * 4} decrypts.")
print(f"[+] TOTAL DESENCRIPCIONES EN EXP 100: {(total_tested + cosmic_tested) * 4} decrypts.")
print(f"[+] Hits encontrados: {hits}")
print("=" * 65)

