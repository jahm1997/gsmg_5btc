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

# Candidatos derivados del segmento Fila 7 (col 4 a 12) y Espiral (79 a 163):
candidates = [
    # Segmento Fila 7 (8 bits)
    "00100010",
    "01000100",
    "10100010",
    "0x22",
    "0x44",
    "22",
    "44",
    "34", # 0x22 en decimal es 34
    "68", # 0x44 en decimal es 68
    # 9 bits (col 4 a 12 completa)
    "001000100",
    "101000100",
    # En la espiral: distancia 84 = phi(196)
    "84",
    "phi196",
    "phi(196)",
    "totient84",
    # Índices espiral
    "79163",
    "79 163",
    "79-163",
    "80164",
    "80 164",
    "80-164",
    # Texto de la espiral entre 80 y 160
    "seedispla",
    "seedisplan",
    "eseeedispla",
    # Hex de los 10 bytes de la espiral
    "32b9b2b2b234b9b83630",
    # Coordenadas compuestas
    "7,4-7,12",
    "(7,4)(7,12)",
    "74712",
    "0x704070c",
    # Conceptos clave
    "rabbithole",
    "pata",
    "madriguera",
    "rabbittoyellow"
]

print("=" * 65)
print("🚀 EJECUTANDO EXPERIMENTO 106: EL SEGMENTO PATA -> MADRIGUERA 🚀")
print("=" * 65)
print(f"[*] Evaluando {len(candidates)} candidatos de la Fila 7 y la distancia espiral 84...")

hits = 0
total_tested = 0

# Pruebas directas contra salph_inner y p32_trailing:
for c in candidates:
    for v in [c, c.lower(), c.upper()]:
        b = v.encode('utf-8')
        h = hashlib.sha256(b).hexdigest().encode('utf-8')
        h_raw = hashlib.sha256(b).digest()
        for p in [b, h, h_raw]:
            total_tested += 1
            if try_decrypt(salph_ct, p, f"salph_inner [{v}]"):
                hits += 1
            if try_decrypt(p32_ct, p, f"p32_trailing [{v}]"):
                hits += 1

# En Cosmic Duality como 4to ingrediente (yinyang):
ybp_candidates = ["BBBYBBBYBBY", "bbbybbbybby", "0x776", "776", "1910", "2476", "915"]
msl_candidates = ["6108766549978798108108736759668", "610876654997879 8108108736759668"]
lw_candidates = ["ciaobella", "theone", "ciaobellao"]
separators = ["", " ", ".", "-"]

cosmic_tested = 0
for ybp in ybp_candidates:
    for msl in msl_candidates:
        for lw in lw_candidates:
            for cand in candidates:
                for sep in separators:
                    full_str = f"{ybp}{sep}{msl}{sep}{lw}{sep}{cand}"
                    b = full_str.encode('utf-8')
                    cosmic_tested += 1
                    if try_decrypt(cosmic_ct, b, f"cosmic [{full_str[:25]}...]"):
                        hits += 1
                    h = hashlib.sha256(b).hexdigest().encode('utf-8')
                    if try_decrypt(cosmic_ct, h, f"cosmic sha256 [{full_str[:25]}...]"):
                        hits += 1

print(f"\n[+] Pruebas directas ejecutadas: {total_tested * 4} decrypts.")
print(f"[+] Pruebas de Cosmic ejecutadas: {cosmic_tested * 4} decrypts.")
print(f"[+] TOTAL DESENCRIPCIONES EN EXP 106: {(total_tested + cosmic_tested) * 4} decrypts.")
print(f"[+] Hits encontrados: {hits}")
print("=" * 65)

