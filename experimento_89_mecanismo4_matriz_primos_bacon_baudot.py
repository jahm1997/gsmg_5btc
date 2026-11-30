# -*- coding: utf-8 -*-
"""
Experimento 89: Mecanismo 4 - Analisis Exhaustivo de la Matriz de Primos 11x11 (121) y 10x11 (110)
1. Cifrado Baconiano (5 bits por letra -> 22 letras en 110 chars, 24 letras en 120 chars)
   - Compuertas binarias: Par/Impar, Vocal/Consonante, Primos/Compuestos, Mayores/Menores a 5.
2. Codigo Baudot / ITA2 de 5 bits
3. Lectura Base-9 por columnas, diagonales y espiral (pares de letras c1*9 + c2)
4. Mapeo a Polybius 9x9 (81 chars) o transposicion 11x11
Probado contra salph_inner, p32_trailing, urlblob y cosmic.
"""
import base64
import hashlib
from pathlib import Path
from Crypto.Cipher import AES

BASE_DIR = Path("puzzles/gsmg_5btc")
BLOBS = {}
for name, fname in [
    ("salph_inner", "ct_salphaseion.txt"),
    ("p32_trailing", "ct_p32_trailing.txt"),
    ("urlblob", "ct_urlblob.txt"),
    ("cosmic", "ct_cosmic.txt"),
]:
    raw = base64.b64decode((BASE_DIR / fname).read_text().strip())
    BLOBS[name] = (raw[8:16], raw[16:])

def evp_md5(pw: bytes, salt: bytes):
    d = b""
    prev = b""
    while len(d) < 48:
        prev = hashlib.md5(prev + pw + salt).digest()
        d += prev
    return d[:32], d[32:48]

def evp_sha256(pw: bytes, salt: bytes):
    d = hashlib.sha256(pw + salt).digest()
    d2 = hashlib.sha256(d + pw + salt).digest()
    return d, d2[:16]

tested_str = set()
hits = 0

def check_decrypt(pwb: bytes, label: str):
    global hits
    for bname, (salt, ct) in BLOBS.items():
        for kdf_name, kdf_fn in [("md5", evp_md5), ("sha256", evp_sha256)]:
            key, iv = kdf_fn(pwb, salt)
            pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                body = pt[:-pad]
                pr = sum(32 <= x < 127 or x in (9, 10, 13) for x in body) / max(1, len(body))
                if pr >= 0.65:
                    print(f"\n[¡¡¡BINGO ENCONTRADO EN MECANISMO 4!!!] {bname} | KDF={kdf_name} | {label}")
                    print(f"Texto Descifrado ({len(body)} B): {body[:150]}")
                    hits += 1

def try_candidate(s: str, label: str):
    if not s or s in tested_str: return
    tested_str.add(s)
    b = s.encode("utf-8")
    h_hex = hashlib.sha256(b).hexdigest().encode("ascii")
    h_raw = hashlib.sha256(b).digest()
    check_decrypt(b, f"{label}:raw")
    check_decrypt(h_hex, f"{label}:sha_hex")
    check_decrypt(h_raw, f"{label}:sha_raw")

MAT_121 = "bbbbbgaehgbhhfffccecebiagfbhgdageghhcfgigagefaaggaeehaccfibacgagiidbighfahehcbehhdfheaffhadchhcfcfhgeggfabfieefaiccbibhhc"
MAT_110 = MAT_121[11:] # Las 10 filas que paso el usuario

# Tabla de Bacon (24 o 26 letras)
BACON_DICT = {}
for i in range(26):
    b_bin = format(i, "05b")
    BACON_DICT[b_bin] = chr(ord('a') + i)

# Compuertas binarias
gates = {
    "odd_1": lambda c: "1" if (ord(c) - ord('a') + 1) % 2 == 1 else "0",
    "even_1": lambda c: "0" if (ord(c) - ord('a') + 1) % 2 == 1 else "1",
    "vowel_1": lambda c: "1" if c in "aei" else "0",
    "cons_1": lambda c: "0" if c in "aei" else "1",
    "prime_1": lambda c: "1" if c in "bceg" else "0",
    "comp_1": lambda c: "0" if c in "bceg" else "1",
    "gt5_1": lambda c: "1" if c in "fghi" else "0",
    "lt5_1": lambda c: "0" if c in "fghi" else "1",
}

print("=== 1. CIFRADO BACONIANO Y 5 BITS ===")
for m_name, seq in [("mat110", MAT_110), ("mat120", MAT_121[:120]), ("mat120_tail", MAT_121[1:])]:
    for g_name, g_fn in gates.items():
        bits = "".join(g_fn(c) for c in seq)
        # Dividir en bloques de 5 bits
        letters_bacon = []
        for i in range(0, len(bits) - 4, 5):
            chunk = bits[i:i+5]
            letters_bacon.append(BACON_DICT.get(chunk, "?"))
        s_bacon = "".join(letters_bacon)
        if "?" not in s_bacon:
            print(f"  [Bacon {m_name}_{g_name}]: {s_bacon}")
            try_candidate(s_bacon, f"bacon_{m_name}_{g_name}")
            try_candidate(s_bacon.upper(), f"bacon_{m_name}_{g_name}_up")

        # Tambien bloques de 8 bits (ASCII)
        letters_ascii = []
        for i in range(0, len(bits) - 7, 8):
            byte_val = int(bits[i:i+8], 2)
            if 32 <= byte_val <= 126:
                letters_ascii.append(chr(byte_val))
            else:
                letters_ascii.append(f"\\x{byte_val:02x}")
        s_ascii = "".join(letters_ascii)
        if not any("\\x" in x for x in letters_ascii):
            print(f"  [ASCII 8-bit {m_name}_{g_name}]: {s_ascii}")
            try_candidate(s_ascii, f"ascii8_{m_name}_{g_name}")

print("\n=== 2. LECTURA POR COLUMNAS Y ESPIRAL EN BASE 9 ===")
# Matriz 11x11 en columnas
cols_11x11 = ["".join(MAT_121[r*11 + c] for r in range(11)) for c in range(11)]
col_str_121 = "".join(cols_11x11)
try_candidate(col_str_121, "col_str_121")

# Pares de columnas en Base 9
for base_zero in (True, False):
    offset = 0 if base_zero else 1
    pairs = [col_str_121[i:i+2] for i in range(0, len(col_str_121) - 1, 2)]
    vals = [(ord(p[0]) - ord('a') + offset) * 9 + (ord(p[1]) - ord('a') + offset) for p in pairs]
    b_txt32 = "".join(chr(v + 32) if (32 <= v + 32 <= 126) else "?" for v in vals)
    if "?" not in b_txt32:
        print(f"  [Cols Base9 +32 (zero={base_zero})]: {b_txt32}")
        try_candidate(b_txt32, f"cols_base9_32_{base_zero}")

# Espiral 11x11 de afuera hacia adentro (estilo Genesis)
grid11 = [MAT_121[r*11:(r+1)*11] for r in range(11)]
def spiral_11x11(g):
    res = []
    top, bottom, left, right = 0, 10, 0, 10
    while top <= bottom and left <= right:
        for c in range(left, right + 1): res.append(g[top][c])
        top += 1
        for r in range(top, bottom + 1): res.append(g[r][right])
        right -= 1
        if top <= bottom:
            for c in range(right, left - 1, -1): res.append(g[bottom][c])
            bottom -= 1
        if left <= right:
            for r in range(bottom, top - 1, -1): res.append(g[r][left])
            left += 1
    return "".join(res)

spiral_str = spiral_11x11(grid11)
try_candidate(spiral_str, "spiral_11x11")
try_candidate(spiral_str[::-1], "spiral_11x11_rev")

print(f"\nTotal evaluados en Mecanismo 4: {len(tested_str)} cadenas ({len(tested_str)*3*8} descifrados AES) | Hits: {hits}")

