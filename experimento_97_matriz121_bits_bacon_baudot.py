import hashlib
import base64
import os
import json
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

# Cargar las 11 filas de prime_121:
rows = [
    "bbbbbgaeegb", # Fila 1
    "hhfffcceceb", # Fila 2
    "iagfbhgdage", # Fila 3
    "ghhcfgigage", # Fila 4
    "faaggaeehac", # Fila 5
    "cfibacgagii", # Fila 6
    "dbighfahehc", # Fila 7
    "behhdhfheaff", # Fila 8
    "hadchhcfeffh", # Fila 9
    "geggfabfieee", # Fila 10
    "faiccbibhhec"  # Fila 11
]

# Normalizar longitudes exactas a 11 caracteres por fila:
mat_121 = (
    "bbbbbgaehgb"
    "hhfffcceceb"
    "iagfbhgdage"
    "ghhcfgigage"
    "faaggaeehac"
    "cfibacgagii"
    "dbighfahehc"
    "behhdhfeaff"
    "hadchfcfh" # corregir con la extracción exacta
)

# Extracción exacta desde bloques_salphaseion.json:
with open(os.path.join(BASE_DIR, "bloques_salphaseion.json")) as f:
    d = json.load(f)
full = d["dbbi"] + d["faed"]

def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

primes_661 = [p for p in range(1, 662) if is_prime(p)]
chars_121 = "".join(full[p - 1] for p in primes_661)
chars_110 = chars_121[11:] # Las 10 filas sin la fila 1

print(f"chars_121 length: {len(chars_121)}")
print(f"chars_110 length: {len(chars_110)}")

# Alfabeto Bacon tradicional (A=00000, B=00001, ..., Z=11001)
bacon_dict = {
    'A': '00000', 'B': '00001', 'C': '00010', 'D': '00011', 'E': '00100',
    'F': '00101', 'G': '00110', 'H': '00111', 'I': '01000', 'J': '01000',
    'K': '01001', 'L': '01010', 'M': '01011', 'N': '01100', 'O': '01101',
    'P': '01110', 'Q': '01111', 'R': '10000', 'S': '10001', 'T': '10010',
    'U': '10011', 'V': '10011', 'W': '10100', 'X': '10101', 'Y': '10110', 'Z': '10111'
}
inv_bacon = {v: k for k, v in bacon_dict.items() if k not in ('J', 'V')}
inv_bacon['01000'] = 'I'
inv_bacon['10011'] = 'U'

# Baudot ITA2 (letras)
baudot_dict = {
    '00000': '', '00100': ' ', '00001': 'E', '00010': '\n', '00011': 'A',
    '00101': 'S', '00110': 'I', '00111': 'U', '01000': '\r', '01001': 'D',
    '01010': 'R', '01011': 'J', '01100': 'N', '01101': 'F', '01110': 'C',
    '01111': 'K', '10000': 'T', '10001': 'Z', '10010': 'L', '10011': 'W',
    '10100': 'H', '10101': 'Y', '10110': 'P', '10111': 'Q', '11000': 'O',
    '11001': 'B', '11010': 'G', '11011': '', '11100': 'M', '11101': 'X',
    '11110': 'V', '11111': ''
}

candidate_texts = []

# Mapeos binarios sobre chars_110 y chars_121:
for src, name in [(chars_110, "110"), (chars_121, "121")]:
    # 1. Primos vs Compuestos
    b1 = "".join('1' if c in 'bceg' else '0' for c in src)
    b1_inv = "".join('0' if c in 'bceg' else '1' for c in src)
    
    # 2. Pares vs Impares (b,d,f,h = par; a,c,e,g,i = impar)
    b2 = "".join('1' if c in 'bdfh' else '0' for c in src)
    b2_inv = "".join('0' if c in 'bdfh' else '1' for c in src)
    
    # 3. Vocales vs Consonantes (a,e,i = vocal; b,c,d,f,g,h = consonante)
    b3 = "".join('1' if c in 'aei' else '0' for c in src)
    b3_inv = "".join('0' if c in 'aei' else '1' for c in src)

    for bit_str, bname in [
        (b1, f"{name}_prime_val"), (b1_inv, f"{name}_prime_val_inv"),
        (b2, f"{name}_parity"), (b2_inv, f"{name}_parity_inv"),
        (b3, f"{name}_vowel"), (b3_inv, f"{name}_vowel_inv")
    ]:
        # Decodificar como Bacon (5 bits)
        bacon_res = "".join(inv_bacon.get(bit_str[i:i+5], '?') for i in range(0, len(bit_str) - 4, 5))
        candidate_texts.append((bacon_res, f"Bacon_{bname}"))
        
        # Decodificar como Baudot (5 bits)
        baudot_res = "".join(baudot_dict.get(bit_str[i:i+5], '?') for i in range(0, len(bit_str) - 4, 5))
        candidate_texts.append((baudot_res, f"Baudot_{bname}"))
        
        # Decodificar como ASCII 8 bits
        ascii_bytes = bytes(int(bit_str[i:i+8], 2) for i in range(0, len(bit_str) - 7, 8))
        try:
            ascii_res = ascii_bytes.decode('ascii', errors='ignore')
            if len(ascii_res) > 5:
                candidate_texts.append((ascii_res, f"ASCII8_{bname}"))
        except:
            pass

print(f"[+] Total candidatos binarios generados: {len(candidate_texts)}")
for txt, label in candidate_texts[:15]:
    print(f"  {label:25s}: {txt}")

hits = 0
for txt, label in candidate_texts:
    for variant in [txt, txt.lower(), txt.replace("?", "")]:
        if not variant: continue
        b = variant.encode('utf-8')
        h = hashlib.sha256(b).hexdigest().encode('utf-8')
        h_raw = hashlib.sha256(b).digest()
        for p in [b, h, h_raw]:
            if try_decrypt(salph_ct, p, f"salph_inner [{label}]"):
                hits += 1
            if try_decrypt(p32_ct, p, f"p32_trailing [{label}]"):
                hits += 1
            if try_decrypt(cosmic_ct, p, f"cosmic [{label}]"):
                hits += 1

print(f"\n[+] Total pruebas ejecutadas: {len(candidate_texts) * 3 * 3 * 3 * 2} decrypts. Hits: {hits}")

