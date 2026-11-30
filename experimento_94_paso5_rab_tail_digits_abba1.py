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

# Cargar abba1
with open(os.path.join(BASE_DIR, "bloques_salphaseion.json")) as f:
    d = json.load(f)
abba1 = d["abba1"]

inv_table = {
    'F': '0', 'U': '2', 'B': '3', 'C': '5', 'D': '6', 'O': '7', 'R': '8', 'A': '9',
    'L': '11', 'E': '12', 'T': '13', 'H': '14', 'I': '15', 'N': '16', 'G': '17', 'K': '18', 'Y': '19',
    'M': '40', 'V': '41', 'P': '42', 'S': '43', 'J': '45', 'Q': '46', 'Z': '47', 'X': '48', 'W': '49'
}

table = {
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
                out.append(table.get(pair, '?'))
                i += 2
            else:
                out.append('?')
                i += 1
        else:
            out.append(table.get(c, '?'))
            i += 1
    return ''.join(out)

tail_64 = "xcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga".upper()
tail_digits = "".join(inv_table.get(c, "") for c in tail_64)

print(f"[*] tail_digits length: {len(tail_digits)} (igual a len(abba1): {len(abba1)})")

# Generar variantes de texto a partir de la relación abba1 y tail_digits
candidatos = []

# 1. Separación por máscara abba1:
sel_a = "".join(tail_digits[i] for i, c in enumerate(abba1) if c == 'a')
sel_b = "".join(tail_digits[i] for i, c in enumerate(abba1) if c == 'b')
candidatos.append(decode_vic(sel_a))
candidatos.append(decode_vic(sel_b))
candidatos.append(decode_vic(sel_a).replace(".", ""))
candidatos.append(decode_vic(sel_b).replace(".", ""))

# 2. Operaciones aritméticas dígito a dígito (mod 10):
# En abba1: a=0, b=1
abba_bits = [0 if c == 'a' else 1 for c in abba1]
t_digits = [int(c) for c in tail_digits]

# suma mod 10
sum_mod10 = "".join(str((t + b) % 10) for t, b in zip(t_digits, abba_bits))
candidatos.append(decode_vic(sum_mod10))

# resta mod 10
sub_mod10 = "".join(str((t - b) % 10) for t, b in zip(t_digits, abba_bits))
candidatos.append(decode_vic(sub_mod10))

# XOR bit a dígito
xor_mod10 = "".join(str(t ^ b) for t, b in zip(t_digits, abba_bits))
candidatos.append(decode_vic(xor_mod10))

# Inversión de abba1 (a=1, b=0)
abba_bits_inv = [1 if c == 'a' else 0 for c in abba1]
sum_mod10_inv = "".join(str((t + b) % 10) for t, b in zip(t_digits, abba_bits_inv))
candidatos.append(decode_vic(sum_mod10_inv))

sub_mod10_inv = "".join(str((t - b) % 10) for t, b in zip(t_digits, abba_bits_inv))
candidatos.append(decode_vic(sub_mod10_inv))

print(f"[+] Textos derivados generados: {len(candidatos)}")
for i, c in enumerate(candidatos):
    print(f"    [{i}] {c[:50]}...")

hits = 0
for cand in candidatos:
    cand_clean = cand.replace("?", "").replace(" ", "").replace(".", "")
    for v in [cand, cand_clean, cand.lower(), cand_clean.lower()]:
        b = v.encode('utf-8')
        h = hashlib.sha256(b).hexdigest().encode('utf-8')
        h_raw = hashlib.sha256(b).digest()
        for p in [b, h, h_raw]:
            if try_decrypt(salph_ct, p, f"salph_inner [{v[:20]}]"):
                hits += 1
            if try_decrypt(p32_ct, p, f"p32_trailing [{v[:20]}]"):
                hits += 1
            if try_decrypt(cosmic_ct, p, f"cosmic [{v[:20]}]"):
                hits += 1

print(f"\n[+] Total pruebas ejecutadas: {len(candidatos) * 4 * 3 * 3 * 2} decrypts. Hits: {hits}")

