import hashlib
import base64
import os
import numpy as np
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

# Matriz 8x8 de bits del sprite del conejo (1 = contorno oscuro, 0 = cuerpo/fondo)
bits_fwd = np.array([
    [0, 0, 0, 0, 1, 0, 1, 0],
    [0, 0, 0, 1, 1, 1, 1, 1],
    [0, 0, 0, 1, 0, 1, 0, 1],
    [0, 0, 1, 1, 0, 1, 0, 1],
    [0, 1, 1, 0, 0, 0, 0, 1],
    [0, 1, 0, 0, 0, 0, 0, 0],
    [0, 1, 0, 0, 1, 0, 0, 0],
    [0, 1, 0, 0, 0, 0, 0, 0]
])
bits_inv = 1 - bits_fwd

flat_fwd = bits_fwd.flatten()
flat_inv = bits_inv.flatten()

tail_64 = "xcpkwgbnaxdgjgdunnvmpabtafpaaxmjylzbuwerdnxydeskuobxcamvdjlqtsga"

# Filtrar tail_64 con los 64 bits del conejo
cand_sel_fwd = "".join(c for c, b in zip(tail_64, flat_fwd) if b == 1)
cand_sel_inv = "".join(c for c, b in zip(tail_64, flat_inv) if b == 1)

# Hashes de los bytes del sprite 8x8
bytes_row_fwd = bytes(int(''.join(map(str, row)), 2) for row in bits_fwd)
bytes_row_inv = bytes(int(''.join(map(str, row)), 2) for row in bits_inv)
bytes_col_fwd = bytes(int(''.join(map(str, bits_fwd[:, c])), 2) for c in range(8))
bytes_col_inv = bytes(int(''.join(map(str, bits_inv[:, c])), 2) for c in range(8))

candidates = [
    # Strings hex de los 8 bytes del sprite
    bytes_row_fwd.hex(),
    bytes_row_inv.hex(),
    bytes_col_fwd.hex(),
    bytes_col_inv.hex(),
    # Cadenas filtradas de tail_64
    cand_sel_fwd,
    cand_sel_inv,
    # Inversiones
    cand_sel_fwd[::-1],
    cand_sel_inv[::-1],
    # Nombre del sprite
    "bunnysprite",
    "rabbitsprite",
    "8x8rabbit",
    "8x8bunny"
]

print("=" * 65)
print("🚀 EJECUTANDO EXPERIMENTO 104: EL SPRITE 8x8 DEL CONEJO EN EL NIDO 🚀")
print("=" * 65)
print(f"[*] Evaluando 64 bits del sprite del conejo cruzados con tail_64...")

hits = 0
total_tested = 0

# Pruebas directas de bytes puros y strings:
raw_byte_list = [bytes_row_fwd, bytes_row_inv, bytes_col_fwd, bytes_col_inv]

for pb in raw_byte_list:
    total_tested += 1
    if try_decrypt(salph_ct, pb, "salph_inner [raw sprite bytes]"):
        hits += 1
    if try_decrypt(p32_ct, pb, "p32_trailing [raw sprite bytes]"):
        hits += 1
    # Hash de los bytes
    h_b = hashlib.sha256(pb).digest()
    if try_decrypt(salph_ct, h_b, "salph_inner [sha256 sprite bytes]"):
        hits += 1
    if try_decrypt(p32_ct, h_b, "p32_trailing [sha256 sprite bytes]"):
        hits += 1

for c in candidates:
    for v in [c, c.lower(), c.upper()]:
        b = v.encode('utf-8')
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
print(f"[+] TOTAL DESENCRIPCIONES EN EXP 104: {(total_tested + cosmic_tested) * 4} decrypts.")
print(f"[+] Hits encontrados: {hits}")
print("=" * 65)

