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

# Cargar el monólogo completo del Arquitecto
with open(os.path.join(BASE_DIR, "architect_full_monologue.txt"), encoding="utf-8") as f:
    monologue = f.read().strip()

m91_upper = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
m91_spaced = "IN CASE YOU MANAGE TO CRACK THIS THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF AND THEY ALSO NEED FUNDS TO LIVE"
m91_punctuated = "IN CASE YOU MANAGE TO CRACK THIS, THE PRIVATE KEYS BELONG TO HALF AND BETTER HALF, AND THEY ALSO NEED FUNDS TO LIVE."

# Colección de respuestas de la Fase 3.2:
phase32_answers = [
    m91_upper,
    m91_upper.lower(),
    m91_spaced,
    m91_spaced.lower(),
    m91_punctuated,
    m91_punctuated.lower(),
    monologue,
    monologue.lower(),
    monologue.upper(),
    # Últimas frases del monólogo
    "CIAOBELLAO",
    "ciaobellao",
    "CIAOBELLA",
    "ciaobella",
    "THEONE",
    "theone",
    # Beaufort key de fase 3.2
    "THEMATRIXHASYOU",
    "thematrixhasyou",
    # M91 partes
    "THEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
    "theprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "INCASEYOUMANAGETOCRACKTHIS",
    "incaseyoumanagetocrackthis"
]

print(f"[*] RUTA A: Probando {len(phase32_answers)} respuestas de la Fase 3.2 como 'shabef anstoo'...")

hits = 0
total_tested = 0

for ans in phase32_answers:
    b_raw = ans.encode('utf-8')
    h_hex = hashlib.sha256(b_raw).hexdigest().encode('utf-8')
    h_bytes = hashlib.sha256(b_raw).digest()
    h2_hex = hashlib.sha256(h_hex).hexdigest().encode('utf-8')
    h2_bytes = hashlib.sha256(h_bytes).digest()
    
    # Probar todos los formatos (texto directo, sha256 hex, sha256 raw, sha256x2 hex, sha256x2 raw)
    for p in [b_raw, h_hex, h_bytes, h2_hex, h2_bytes]:
        total_tested += 1
        if try_decrypt(salph_ct, p, f"salph_inner [{ans[:25]}...]"):
            hits += 1
        if try_decrypt(p32_ct, p, f"p32_trailing [{ans[:25]}...]"):
            hits += 1

print(f"[+] Total pruebas en Ruta A: {total_tested * 4} decrypts. Hits: {hits}")

