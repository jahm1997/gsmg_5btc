import os
import re
import hashlib
from PIL import Image
import numpy as np
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# 1. Load AES Oracles
ORACLES = {}
def load_oracle(name, path):
    if os.path.exists(path):
        with open(path, 'rb') as f:
            data = f.read().strip()
            # If base64 or raw openssl "Salted__"
            if data.startswith(b'Salted__'):
                ORACLES[name] = data
            else:
                import base64
                try:
                    b = base64.b64decode(data)
                    if b.startswith(b'Salted__'):
                        ORACLES[name] = b
                except Exception:
                    pass

load_oracle('salph_inner', 'c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/ct_salphaseion.txt')
load_oracle('cosmic', 'c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/ct_cosmic.txt')
load_oracle('p32_trailing', 'c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/ct_p32_trailing.txt')
load_oracle('urlblob', 'c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/ct_urlblob.txt')

print(f"Loaded {len(ORACLES)} oracles: {list(ORACLES.keys())}")

def evp_bytes_to_key(password_bytes, salt, key_len=32, iv_len=16):
    d = b''
    d_i = b''
    while len(d) < (key_len + iv_len):
        d_i = hashlib.md5(d_i + password_bytes + salt).digest()
        d += d_i
    return d[:key_len], d[key_len:key_len + iv_len]

def test_key(cand_str):
    if not cand_str:
        return
    pwd = cand_str.encode('utf-8')
    for name, raw in ORACLES.items():
        salt = raw[8:16]
        ct = raw[16:]
        key, iv = evp_bytes_to_key(pwd, salt)
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        decryptor = cipher.decryptor()
        try:
            pt = decryptor.update(ct) + decryptor.finalize()
            pad = pt[-1]
            if 1 <= pad <= 16 and pt.endswith(bytes([pad]) * pad):
                clean_pt = pt[:-pad]
                print(f"\n🔥🔥🔥 HIT! Oracle: {name} | Key: '{cand_str}' | Plaintext: {clean_pt} 🔥🔥🔥")
                return True
        except Exception:
            pass
    return False

# 2. Extract puzzle grid 14x14
img = Image.open('c:\PROYECTOS\jahm1997/curva eliptica/puzzles/gsmg_5btc/puzzle.png').convert('RGB')
arr = np.array(img)
cell_w = 1048.0 / 14.0
cell_h = 1047.0 / 14.0

grid = []
for r in range(14):
    row = []
    for c in range(14):
        cx = int((c + 0.5) * cell_w)
        cy = int((r + 0.5) * cell_h)
        rgb = arr[cy, cx]
        R, G, B = int(rgb[0]), int(rgb[1]), int(rgb[2])
        if R > 180 and G > 180 and B < 120: val = 'Y'
        elif B > 150 and R < 120 and G < 120: val = 'U'
        elif R < 60 and G < 60 and B < 60: val = '0'
        elif R == 254 and G == 254 and B == 254: val = 'F'
        elif R > 200 and G > 200 and B > 200: val = '1'
        else: val = '?'
        row.append(val)
    grid.append(row)

dbbi = 'dbbibfbhccbegbihabebeihbeggegebebbgehhebhhfbabfdhbeffcdbbfcccgbfbeeggecbedcibfbffgigbeeeabe'

# Upper triangle (r < c, 91 cells)
upper_cells = [(r, c, grid[r][c]) for r in range(14) for c in range(14) if r < c]
# Lower triangle (r > c, 91 cells)
lower_cells = [(r, c, grid[r][c]) for r in range(14) for c in range(14) if r > c]

# Different orderings of 91 cells:
# 1. Raster (row by row)
# 2. Columnar (col by col)
# 3. Diagonal-parallel (d = c - r for upper, r - c for lower)
# 4. Antidiagonal-parallel (r + c)

print("\n--- Analizando Mapeo en Triángulo Superior (91 celdas) ---")
# Let's extract dbbi chars on colored cells (U and Y)
upper_colored_chars = []
for idx, (r, c, col) in enumerate(upper_cells):
    char = dbbi[idx]
    if col in ('U', 'Y'):
        upper_colored_chars.append((r, c, col, char, idx))

print(f"Upper colored chars ({len(upper_colored_chars)} celdas):")
for u in upper_colored_chars:
    print(f"  Pos dbbi {u[4]+1:02d} | Coord ({u[0]},{u[1]}) | Color {u[2]} | Char: {u[3]}")

upper_u_str = "".join([u[3] for u in upper_colored_chars if u[2] == 'U'])
upper_y_str = "".join([u[3] for u in upper_colored_chars if u[2] == 'Y'])
print(f"Upper Blue chars ({len(upper_u_str)}): {upper_u_str}")
print(f"Upper Yellow chars ({len(upper_y_str)}): {upper_y_str}")

print("\n--- Analizando Mapeo en Triángulo Inferior (91 celdas) ---")
lower_colored_chars = []
for idx, (r, c, col) in enumerate(lower_cells):
    char = dbbi[idx]
    if col in ('U', 'Y', 'F'):
        lower_colored_chars.append((r, c, col, char, idx))

print(f"Lower colored/F chars ({len(lower_colored_chars)} celdas):")
for l in lower_colored_chars:
    print(f"  Pos dbbi {l[4]+1:02d} | Coord ({l[0]},{l[1]}) | Color {l[2]} | Char: {l[3]}")

lower_u_str = "".join([l[3] for l in lower_colored_chars if l[2] == 'U'])
lower_y_str = "".join([l[3] for l in lower_colored_chars if l[2] == 'Y'])
print(f"Lower Blue chars ({len(lower_u_str)}): {lower_u_str}")
print(f"Lower Yellow chars ({len(lower_y_str)}): {lower_y_str}")

# Check what character lands on #FEFEFE
fefefe_char = [l for l in lower_colored_chars if l[2] == 'F']
print(f"Char on #FEFEFE: {fefefe_char}")

# 3. Test VIC / Polybius / Alphabet shifts on extracted strings
candidates_to_test = set()

# Raw extractions
for s in [upper_u_str, upper_y_str, lower_u_str, lower_y_str,
          upper_u_str + upper_y_str, upper_y_str + upper_u_str,
          lower_u_str + lower_y_str, lower_y_str + lower_u_str,
          upper_y_str + lower_y_str, upper_u_str + lower_u_str]:
    candidates_to_test.add(s)

# 18 surviving chars
surviving_18 = "bbbaegbhhfffccecia"
candidates_to_test.add(surviving_18)
candidates_to_test.add(surviving_18[::-1])

# 6 discordant chars
discordant_6 = "bbgheb"
candidates_to_test.add(discordant_6)

# Test simple Caesar shifts (0..25) and Atbash on these strings
alphabet = "abcdefghijklmnopqrstuvwxyz"
for base_s in [surviving_18, upper_u_str, upper_y_str, lower_u_str, lower_y_str, discordant_6]:
    for shift in range(1, 26):
        shifted = "".join([alphabet[(ord(c) - ord('a') + shift) % 26] for c in base_s if c in alphabet])
        candidates_to_test.add(shifted)
        # Atbash
        atb = "".join([alphabet[25 - (ord(c) - ord('a'))] for c in base_s if c in alphabet])
        candidates_to_test.add(atb)

# Test mappings to English words with common letter frequencies
# What if a..i is mapped to the most common letters in English (E, T, A, O, I, N, S, H, R)?
etaoin = "etaoinshr"
for base_s in [surviving_18, discordant_6]:
    mapped = "".join([etaoin[ord(c) - ord('a')] for c in base_s if 'a' <= c <= 'i'])
    candidates_to_test.add(mapped)

# Test salvation-themed words combined with these tokens
salvation_words = ["salvation", "salphaseion", "savior", "save", "grace", "faith", "hope", "peace", "heaven", "light"]
for w in salvation_words:
    candidates_to_test.add(w)
    candidates_to_test.add(f"{w} {surviving_18}")
    candidates_to_test.add(f"{surviving_18} {w}")
    candidates_to_test.add(f"{w} {discordant_6}")

print(f"\nProbando {len(candidates_to_test)} candidatos contra los 4 oráculos AES...")
hits = 0
for cand in candidates_to_test:
    if test_key(cand):
        hits += 1

print(f"Fin de evaluación inicial: {hits} hits encontrados.")

