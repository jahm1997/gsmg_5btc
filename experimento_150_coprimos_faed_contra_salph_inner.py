#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Experimento 150 (Tarea 1): La máscara de 144 coprimos de faed directamente contra salph_inner.
- faed: 570 chars, phi(570) = 144 coprimos exactos
- abba1 (104 bits: matrixsumlist) + abba2 (40 bits: enter) = 144 bits
- Generación de candidatos vía:
  1. Filtro de bits (bit=1, bit=0)
  2. Decimal -> Hex -> ASCII (Zeroed Out)
  3. VIC straddling checkerboard
  4. Beaufort / Vigenere con claves temáticas (THEMATRIXHASYOU, SALVATION, etc.)
  5. Ventanas de 64 caracteres
  6. Evaluación contra salph_inner (80 bytes, salt 3ab585348552415d)
"""
import base64, binascii, hashlib, json, math, os, sys
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

# Cargar salph_inner
p_salph = os.path.join(BASE_DIR, "ct_salphaseion.txt")
raw_salph = open(p_salph, "rb").read().strip()
try: blob_salph = base64.b64decode(raw_salph)
except Exception: blob_salph = raw_salph
assert blob_salph.startswith(b"Salted__")
SALT = blob_salph[8:16]
CT = blob_salph[16:]
print(f"salph_inner cargado: salt={SALT.hex()}, ct={len(CT)} bytes")

def evp(pw_str, salt, md):
    pw = pw_str.encode("utf-8", errors="ignore")
    dg = hashlib.md5 if md == "md5" else hashlib.sha256
    dt = b""; kv = b""
    while len(kv) < 48:
        h = dg()
        if dt: h.update(dt)
        h.update(pw); h.update(salt); dt = h.digest(); kv += dt
    return kv[:32], kv[32:48]

def test_salph(pw_candidate, desc=""):
    passwords = {pw_candidate}
    h = hashlib.sha256(pw_candidate.encode("utf-8", errors="ignore")).hexdigest()
    passwords.add(h)
    passwords.add(hashlib.sha256(h.encode("utf-8")).hexdigest())

    for pw in passwords:
        for md in ("sha256", "md5"):
            k, iv = evp(pw, SALT, md)
            d = Cipher(algorithms.AES(k), modes.CBC(iv), backend=default_backend()).decryptor()
            try:
                p = d.update(CT) + d.finalize()
                pad = p[-1]
                if 1 <= pad <= 16 and p[-pad:] == bytes([pad]) * pad:
                    pt = p[:-pad]
                    printable = sum(1 for b in pt if 32 <= b < 127 or b in (10, 13))
                    ratio = printable / max(1, len(pt))
                    if ratio >= 0.65:
                        print(f"\n" + "="*50)
                        print(f"🎉🎉🎉 ¡¡¡SALPH_INNER DESCIFRADO EXITOSAMENTE!!! 🎉🎉🎉")
                        print(f"Origen: {desc}")
                        print(f"Clave: '{pw}'")
                        print(f"KDF: {md}")
                        print(f"Texto plano ({len(pt)} bytes): {pt.decode('utf-8', errors='replace')}")
                        print("="*50 + "\n")
                        return True
            except Exception:
                pass
    return False

# Cargar faed y bits
with open(os.path.join(BASE_DIR, "bloques_salphaseion.json")) as f:
    d = json.load(f)

faed = d["faed"]
abba1 = d["abba1"] # 104
# abba2 de "enter"
enter_bits = "".join(bin(ord(c))[2:].rjust(8, '0') for c in "enter")
bits_144 = (abba1.replace("a", "0").replace("b", "1") + enter_bits)
assert len(bits_144) == 144

coprimes_570 = [i for i in range(1, 571) if math.gcd(i, 570) == 1]
assert len(coprimes_570) == 144
chars_144 = "".join(faed[i - 1] for i in coprimes_570)

char_to_digit = {c: str(i) for i, c in enumerate("abcdefghi", 1)}
digits_144 = [int(char_to_digit[c]) for c in chars_144]
bits_list = [int(b) for b in bits_144]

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
                out.append(table_vic.get(d_str[i:i+2], '?'))
                i += 2
            else:
                out.append('?')
                i += 1
        else:
            out.append(table_vic.get(c, '?'))
            i += 1
    return "".join(out)

candidates = []

# 1. Chars 144 directo
candidates.append((chars_144, "chars_144_directo"))

# 2. Filtrado por bits
sel_1 = "".join(c for c, b in zip(chars_144, bits_list) if b == 1)
sel_0 = "".join(c for c, b in zip(chars_144, bits_list) if b == 0)
candidates.append((sel_1, "chars_sel_bit_1"))
candidates.append((sel_0, "chars_sel_bit_0"))

# 3. Decimal -> Hex -> ASCII (Zeroed Out)
zeroed_d1 = "".join(str(d) if b == 1 else "0" for d, b in zip(digits_144, bits_list))
try:
    h1 = hex(int(zeroed_d1))[2:]
    if len(h1) % 2 != 0: h1 = "0" + h1
    txt1 = binascii.unhexlify(h1).decode("latin1", errors="ignore")
    candidates.append((txt1, "zeroed_d1_hex_ascii"))
except Exception: pass

zeroed_d0 = "".join(str(d) if b == 0 else "0" for d, b in zip(digits_144, bits_list))
try:
    h0 = hex(int(zeroed_d0))[2:]
    if len(h0) % 2 != 0: h0 = "0" + h0
    txt0 = binascii.unhexlify(h0).decode("latin1", errors="ignore")
    candidates.append((txt0, "zeroed_d0_hex_ascii"))
except Exception: pass

# 4. Decodificaciones VIC
vic_sum = decode_vic("".join(str((d + b) % 10) for d, b in zip(digits_144, bits_list)))
vic_sub = decode_vic("".join(str((d - b) % 10) for d, b in zip(digits_144, bits_list)))
vic_xor = decode_vic("".join(str(d ^ b) for d, b in zip(digits_144, bits_list)))
candidates.append((vic_sum, "vic_sum_mod10"))
candidates.append((vic_sub, "vic_sub_mod10"))
candidates.append((vic_xor, "vic_xor"))

# 5. Cifrados polialfabéticos Beaufort / Vigenere sobre chars_144
def vigenere(text, key, decrypt=True):
    res = []
    text = text.lower()
    key = key.lower()
    for i, c in enumerate(text):
        if 'a' <= c <= 'z':
            shift = ord(key[i % len(key)]) - ord('a')
            if decrypt:
                res.append(chr((ord(c) - ord('a') - shift) % 26 + ord('a')))
            else:
                res.append(chr((ord(c) - ord('a') + shift) % 26 + ord('a')))
        else:
            res.append(c)
    return "".join(res)

def beaufort(text, key):
    res = []
    text = text.lower()
    key = key.lower()
    for i, c in enumerate(text):
        if 'a' <= c <= 'z':
            k_val = ord(key[i % len(key)]) - ord('a')
            c_val = ord(c) - ord('a')
            res.append(chr((k_val - c_val) % 26 + ord('a')))
        else:
            res.append(c)
    return "".join(res)

THEME_KEYS = [
    "thematrixhasyou",
    "salvation",
    "salphaseion",
    "cosmicduality",
    "thewarning",
    "logic",
    "enter",
    "yinyang",
]

for k in THEME_KEYS:
    candidates.append((vigenere(chars_144, k), f"vigenere_{k}"))
    candidates.append((beaufort(chars_144, k), f"beaufort_{k}"))
    candidates.append((vigenere(sel_1, k), f"vigenere_{k}_sel1"))
    candidates.append((beaufort(sel_1, k), f"beaufort_{k}_sel1"))

# 6. Ventanas de 64 caracteres de los candidatos
extra_windows = []
for c_text, desc in list(candidates):
    if len(c_text) >= 64:
        extra_windows.append((c_text[:64], f"{desc}_first64"))
        extra_windows.append((c_text[-64:], f"{desc}_last64"))
candidates.extend(extra_windows)

print(f"Probando {len(candidates)} candidatos generados contra salph_inner...")
hits = 0
for cand, desc in candidates:
    if test_salph(cand, desc):
        hits += 1
        break

if hits == 0:
    print("Ninguna transformación directa de los 144 coprimos abrió salph_inner.")

