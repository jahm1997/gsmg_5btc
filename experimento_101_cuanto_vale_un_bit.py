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

# Interpretaciones de "¿Cuánto vale un bit?":
# 1. En A1Z26: B=2, I=9, T=20 -> BIT = 31 (concatenado: 2920, hex 0xb68)
#    RAB (21) + BIT (31) = 52
# 2. En VIC digits: B=3, I=15, T=13 -> 31513
# 3. En Bitcoin: 1 bit = 100 satoshis (100 sats / 0.000001 BTC)
# 4. En Física Cuántica / Telegram #23159: "superposition" / "qubit"
# 5. Operaciones de 1812 con BIT (31):
#    1812 + 31 = 1843 | 1812 - 31 = 1781 | 1812 * 31 = 56172
candidates = [
    # Valores numéricos de BIT en A1Z26
    "31",
    "2920",
    "0xb68",
    "b68",
    # Suma de RAB + BIT
    "52",
    "2131",
    "21 31",
    "21-31",
    "18122920",
    "1812 2920",
    "1812-2920",
    # En el tablero VIC
    "31513",
    "3 15 13",
    "3,15,13",
    # En Bitcoin (subunidad bit)
    "100satoshis",
    "100 satoshis",
    "100sats",
    "100 sats",
    "100",
    "1bit",
    "1 bit",
    "onebit",
    "one bit",
    "microbitcoin",
    "0.000001",
    # Respuestas de Jrk Bgrt en Telegram (#23159: "Are you a 1 or a 0?")
    "superposition",
    "superpositions",
    "qubit",
    "zeroorone",
    "oneorzero",
    "1or0",
    "0or1",
    # Operaciones 1812 y 31
    "1843",
    "1781",
    "56172",
    # Conceptos combinados
    "rabbit52",
    "rabbit31",
    "rab21bit31",
    "rab21_bit31"
]

print("=" * 65)
print("🚀 EJECUTANDO EXPERIMENTO 101: ¿CUÁNTO VALE UN BIT? 🚀")
print("=" * 65)
print(f"[*] Probando {len(candidates)} interpretaciones matemáticas de 'BIT'...")

hits = 0
total_tested = 0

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

# En Cosmic Duality como 4to ingrediente:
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
print(f"[+] TOTAL DESENCRIPCIONES EN EXP 101: {(total_tested + cosmic_tested) * 4} decrypts.")
print(f"[+] Hits encontrados: {hits}")
print("=" * 65)

