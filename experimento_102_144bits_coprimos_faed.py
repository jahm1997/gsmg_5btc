import hashlib
import base64
import os
import json
import math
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

# Cargar faed y abba1 de bloques_salphaseion.json
with open(os.path.join(BASE_DIR, "bloques_salphaseion.json")) as f:
    d = json.load(f)

faed = d["faed"]
abba1 = d["abba1"] # 104 chars
# abba2 = "enter" en binario a/b (40 chars):
abba2 = "abbaabababbabbbaabbbababbbaabababbbaaba"
if len(abba2) == 39:
    # Asegurar exactamente 40 bits de enter
    enter_bits = "".join(bin(ord(c))[2:].rjust(8, '0') for c in "enter")
    abba2 = enter_bits.replace("0", "a").replace("1", "b")

bits_144 = (abba1 + abba2).replace("a", "0").replace("b", "1")
print(f"[*] Bits binarios totales (abba1 + abba2): {len(bits_144)}")

# Extraer las 144 posiciones coprimas de faed (570)
coprimes_570 = [i for i in range(1, 571) if math.gcd(i, 570) == 1]
print(f"[*] Posiciones coprimas de faed (longitud 570): {len(coprimes_570)}")

chars_144 = "".join(faed[i - 1] for i in coprimes_570)

# Mapeo a..i -> 1..9
char_to_digit = {c: str(i) for i, c in enumerate("abcdefghi", 1)}
digits_144 = [int(char_to_digit.get(c, '0')) for c in chars_144]
bits_list = [int(b) for b in bits_144]

# Tablero VIC de Phase 3.2
table_vic = {
    '0': 'F', '2': 'U', '3': 'B', '5': 'C', '6': 'D', '7': 'O', '8': 'R', '9': 'A',
    '10': '.', '11': 'L', '12': 'E', '13': 'T', '14': 'H', '15': 'I', '16': 'N', '17': 'G', '18': 'K', '19': 'Y',
    '40': 'M', '41': 'V', '42': 'P', '43': 'S', '44': '.', '45': 'J', '46': 'Q', '47': 'Z', '48': 'X', '49': 'W',
}

def decode_vic(d_str):
    out = []
    i = 0
    while i < len(d_str):
        c = d_str[i]
        if c in ('1', '4'):
            if i + 1 < len(d_str):
                pair = d_str[i:i+2]
                out.append(table_vic.get(pair, '?'))
                i += 2
            else:
                out.append('?')
                i += 1
        else:
            out.append(table_vic.get(c, '?'))
            i += 1
    return "".join(out)

candidates = []

# 1. Filtro por bits:
sel_1 = "".join(c for c, b in zip(chars_144, bits_list) if b == 1)
sel_0 = "".join(c for c, b in zip(chars_144, bits_list) if b == 0)
candidates.append(sel_1)
candidates.append(sel_0)

# 2. Conversión Decimal a Hex (como lastwordsbeforearchichoice):
# A) Reemplazar por 0 donde el bit es 0 (Zeroed Out):
zeroed_d = "".join(str(d) if b == 1 else "0" for d, b in zip(digits_144, bits_list))
try:
    n_z = int(zeroed_d)
    h_z = hex(n_z)[2:]
    if len(h_z) % 2 != 0: h_z = '0' + h_z
    txt_z = bytes.fromhex(h_z).decode('latin1', errors='ignore')
    candidates.append(txt_z)
except Exception:
    pass

# B) Reemplazar por 0 donde el bit es 1:
zeroed_inv_d = "".join(str(d) if b == 0 else "0" for d, b in zip(digits_144, bits_list))
try:
    n_zi = int(zeroed_inv_d)
    h_zi = hex(n_zi)[2:]
    if len(h_zi) % 2 != 0: h_zi = '0' + h_zi
    txt_zi = bytes.fromhex(h_zi).decode('latin1', errors='ignore')
    candidates.append(txt_zi)
except Exception:
    pass

# 3. Operaciones aritméticas y decodificación VIC:
# Modulo 10 suma:
sum_d = "".join(str((d + b) % 10) for d, b in zip(digits_144, bits_list))
candidates.append(decode_vic(sum_d))

# Modulo 10 resta:
sub_d = "".join(str((d - b) % 10) for d, b in zip(digits_144, bits_list))
candidates.append(decode_vic(sub_d))

# XOR bit con dígito:
xor_d = "".join(str(d ^ b) for d, b in zip(digits_144, bits_list))
candidates.append(decode_vic(xor_d))

# VIC directo sobre los dígitos filtrados
d_sel_1 = "".join(str(d) for d, b in zip(digits_144, bits_list) if b == 1)
d_sel_0 = "".join(str(d) for d, b in zip(digits_144, bits_list) if b == 0)
candidates.append(decode_vic(d_sel_1))
candidates.append(decode_vic(d_sel_0))

# 4. Los primeros 64 caracteres de cada candidato (para oráculos de 64 bytes):
trimmed = []
for c in candidates:
    if len(c) >= 64:
        trimmed.append(c[:64])
        trimmed.append(c[-64:])
candidates.extend(trimmed)

# Limpiar candidatos únicos
final_candidates = list(set(c for c in candidates if c))
print(f"[+] Total candidatos derivados de 144 bits x 144 coprimos: {len(final_candidates)}")
for i, c in enumerate(final_candidates[:8]):
    print(f"    [{i}] ({len(c)} chars): {repr(c[:40])}...")

print("=" * 65)
print("🚀 EJECUTANDO EXPERIMENTO 102: 144 BITS x 144 COPRIMOS DE FAED 🚀")
print("=" * 65)

hits = 0
total_tested = 0

# Pruebas directas contra salph_inner y p32_trailing:
for cand in final_candidates:
    for v in [cand, cand.lower(), cand.upper()]:
        b = v.encode('utf-8', errors='ignore')
        h = hashlib.sha256(b).hexdigest().encode('utf-8')
        h_raw = hashlib.sha256(b).digest()
        for p in [b, h, h_raw]:
            total_tested += 1
            if try_decrypt(salph_ct, p, f"salph_inner [{v[:20]}]"):
                hits += 1
            if try_decrypt(p32_ct, p, f"p32_trailing [{v[:20]}]"):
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
            for cand in final_candidates:
                for sep in separators:
                    full_str = f"{ybp}{sep}{msl}{sep}{lw}{sep}{cand}"
                    b = full_str.encode('utf-8', errors='ignore')
                    cosmic_tested += 1
                    if try_decrypt(cosmic_ct, b, f"cosmic [{full_str[:25]}...]"):
                        hits += 1
                    h = hashlib.sha256(b).hexdigest().encode('utf-8')
                    if try_decrypt(cosmic_ct, h, f"cosmic sha256 [{full_str[:25]}...]"):
                        hits += 1

print(f"\n[+] Pruebas directas ejecutadas: {total_tested * 4} decrypts.")
print(f"[+] Pruebas de Cosmic ejecutadas: {cosmic_tested * 4} decrypts.")
print(f"[+] TOTAL DESENCRIPCIONES EN EXP 102: {(total_tested + cosmic_tested) * 4} decrypts.")
print(f"[+] Hits encontrados: {hits}")
print("=" * 65)

