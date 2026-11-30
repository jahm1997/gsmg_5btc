# -*- coding: utf-8 -*-
"""
Experimento Integral 3:
1. Cruce Coprimo phi(91)=72 (dbbi) vs phi(570)=144 (faed) y 12x12 Ulam.
2. Decodificacion VIC Straddling Checkerboard sobre dbbi y faed (con 'zeroed out' en primos/coprimos/simbolos y marcadores {1,4}, {2,1}, etc.).
3. Espirales de Ulam genuinas (centro hacia afuera, 8 simetrias) sobre 14x14 (Genesis), 12x12 (144), 11x11 (121), 8x8 (64), 7x7 (49) y 7x13 (91).
4. Field-decode (int -> hex -> ASCII, como en agda y cfob) con insercion/reemplazo de ceros ('o'->0) en posiciones primas/coprimas/Ulam.
5. Pruebas de doble-shabef (sha256(sha256(x)) y sha256(x)+sha256(y)) + colores hex sobre los 4 candados AES.
"""
import base64
import binascii
import hashlib
import math
import re
from pathlib import Path
from Crypto.Cipher import AES

BASE_DIR = Path("puzzles/gsmg_5btc")

wt = (BASE_DIR / "hj_docs_WALKTHROUGH.md").read_text(encoding="utf-8")
at = (BASE_DIR / "hj_content_attempts.js").read_text(encoding="utf-8")

# 0. Ver que intentos previos mencionan straddling en hj_content_attempts.js
print("=== REVISION DE 'STRADDLING' EN ATTEMPTS ===")
for m in re.finditer(r'"id":\s*"([^"]+)"[\s\S]{1,1200}?"insight":\s*"([^"]+)"', at):
    block = m.group(0)
    if "straddling" in block.lower():
        print(f"  - {m.group(1)}: {m.group(2)[:140]}...")

# Extraer DBBI y FAED
DBBI = re.search(r"\b(dbbi[a-i]{87})\b", wt + "\n" + at).group(1)
FAED = re.search(r"\b(faed[a-i]{566})\b", wt + "\n" + at).group(1)
M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
DIFF91 = "".join(chr(((ord(DBBI[i]) - ord('a')) - (ord(M91[i]) - ord('A'))) % 26 + ord('A')) for i in range(91))

# Cargar los 4 blobs AES autenticos
BLOBS = {}
for name, fname in [
    ("salph_inner", "ct_salphaseion.txt"),
    ("p32_trailing", "ct_p32_trailing.txt"),
    ("urlblob", "ct_urlblob.txt"),
    ("cosmic", "ct_cosmic.txt"),
]:
    raw = base64.b64decode((BASE_DIR / fname).read_text().strip())
    BLOBS[name] = (raw[8:16], raw[16:])

def evp_bytes_to_key(password_bytes: bytes, salt: bytes):
    d = b""
    prev = b""
    while len(d) < 48:
        prev = hashlib.md5(prev + password_bytes + salt).digest()
        d += prev
    return d[:32], d[32:48]

tested_passwords = set()
real_hits = 0

def test_password(cand_str: str, label: str):
    global real_hits
    if not cand_str or cand_str in tested_passwords:
        return
    tested_passwords.add(cand_str)
    b_utf8 = cand_str.encode("utf-8", errors="ignore")
    h1_hex = hashlib.sha256(b_utf8).hexdigest().encode("ascii")
    h1_raw = hashlib.sha256(b_utf8).digest()
    h2_hex = hashlib.sha256(h1_hex).hexdigest().encode("ascii")
    h2_raw_hex = hashlib.sha256(h1_raw).hexdigest().encode("ascii")

    for mode_label, pw_bytes in [
        ("ascii", b_utf8),
        ("sha256_hex", h1_hex),
        ("sha256_raw", h1_raw),
        ("sha256x2_hex", h2_hex),
        ("sha256_raw_then_hex", h2_raw_hex),
    ]:
        for bname, (salt, ct) in BLOBS.items():
            key, iv = evp_bytes_to_key(pw_bytes, salt)
            pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                body = pt[:-pad]
                printable = sum(32 <= b < 127 or b in (9, 10, 13) for b in body) / max(1, len(body))
                if printable >= 0.72:
                    print(f"\n[!!! AES HIT !!!] {bname} | {label} ({mode_label}): {cand_str[:60]} -> {body[:100]}")
                    real_hits += 1

def is_prime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5) + 1):
        if n % i == 0: return False
    return True

# ==============================================================================
# PARTE 1: CRUCE COPRIMO phi(91)=72 (DBBI) vs phi(570)=144 (FAED)
# ==============================================================================
print("\n=== PARTE 1: CRUCE COPRIMO 72 (DBBI) vs 144 (FAED) ===")
dbbi_cop72 = [ord(DBBI[i-1]) - ord('a') + 1 for i in range(1, 92) if math.gcd(i, 91) == 1]
diff_cop72 = [ord(DIFF91[i-1]) - ord('A') for i in range(1, 92) if math.gcd(i, 91) == 1]
faed_cop144 = [ord(FAED[i-1]) - ord('a') + 1 for i in range(1, 571) if math.gcd(i, 570) == 1]

# Emparejar cada elemento j (0..71) de dbbi_cop72 con el par (2j, 2j+1) o (j, j+72) de faed_cop144
cruce_candidates = []
for name_pair, pairs72 in [
    ("adj_pairs", [(faed_cop144[2*j], faed_cop144[2*j+1]) for j in range(72)]),
    ("half_pairs", [(faed_cop144[j], faed_cop144[j+72]) for j in range(72)]),
    ("mirror_pairs", [(faed_cop144[j], faed_cop144[143-j]) for j in range(72)]),
]:
    # Variantes aritmeticas sobre (d, f1, f2)
    s_base9_sub = "".join(chr((( (f1 - 1)*9 + (f2 - 1) - d ) % 26) + ord('a')) for d, (f1, f2) in zip(dbbi_cop72, pairs72))
    s_base9_add = "".join(chr((( (f1 - 1)*9 + (f2 - 1) + d ) % 26) + ord('a')) for d, (f1, f2) in zip(dbbi_cop72, pairs72))
    s_dec_sub = "".join(chr((( f1*10 + f2 - d ) % 26) + ord('a')) for d, (f1, f2) in zip(dbbi_cop72, pairs72))
    s_xor = "".join(chr((((f1 * f2) ^ d) % 26) + ord('a')) for d, (f1, f2) in zip(dbbi_cop72, pairs72))
    # 72 chars = 9 bytes de 8 bits si tomamos paridad
    bits72 = "".join(str((d + f1 + f2) % 2) for d, (f1, f2) in zip(dbbi_cop72, pairs72))
    ascii9 = "".join(chr(int(bits72[k:k+8], 2)) for k in range(0, 72, 8))
    cruce_candidates.extend([
        (f"coprime_{name_pair}_b9sub", s_base9_sub),
        (f"coprime_{name_pair}_b9add", s_base9_add),
        (f"coprime_{name_pair}_decsub", s_dec_sub),
        (f"coprime_{name_pair}_xor", s_xor),
        (f"coprime_{name_pair}_ascii9", ascii9),
    ])

# Tambien 72 pares de faed_cop144 en base 9 -> int -> hex -> ascii
faed_cop_str = "".join(FAED[i-1] for i in range(1, 571) if math.gcd(i, 570) == 1)
dbbi_cop_str = "".join(DBBI[i-1] for i in range(1, 92) if math.gcd(i, 91) == 1)
cruce_candidates.append(("faed_cop144_raw", faed_cop_str))
cruce_candidates.append(("dbbi_cop72_raw", dbbi_cop_str))

for lbl, cand in cruce_candidates:
    test_password(cand, lbl)

# ==============================================================================
# PARTE 2: DECODIFICACION VIC STRADDLING CHECKERBOARD SOBRE DBBI Y FAED
# ==============================================================================
print("=== PARTE 2: VIC STRADDLING CHECKERBOARD CON ZERO-OUT ===")
def decode_vic_checkerboard(digit_str: str, alphabet28: str, m1: str, m2: str) -> str:
    """Decodifica una cadena de digitos (0..9 o 1..9) usando un tablero straddling de 10 columnas."""
    cols = [str(d) for d in range(10)]
    top_cols = [c for c in cols if c not in (m1, m2)]
    table = {}
    # Fila superior: 8 letras en las columnas que no son m1 ni m2
    for idx, c in enumerate(top_cols):
        if idx < len(alphabet28):
            table[c] = alphabet28[idx]
    # Segunda fila (prefijo m1): 10 celdas
    for idx, c in enumerate(cols):
        pos = 8 + idx
        if pos < len(alphabet28):
            table[m1 + c] = alphabet28[pos]
    # Tercera fila (prefijo m2): 10 celdas
    for idx, c in enumerate(cols):
        pos = 18 + idx
        if pos < len(alphabet28):
            table[m2 + c] = alphabet28[pos]
    out = []
    i = 0
    n = len(digit_str)
    while i < n:
        ch = digit_str[i]
        if ch in (m1, m2):
            if i + 1 < n:
                out.append(table.get(digit_str[i:i+2], "?"))
                i += 2
            else:
                break
        else:
            out.append(table.get(ch, "?"))
            i += 1
    return "".join(out)

VIC_ALPHABETS = [
    ("p32_vic1", "FUBCDORA.LETHINGKYMVPS.JQZXW"),
    ("p32_vic2", "fubcdora/lethingkymvpszjqwx."),
    ("std_etaon", "ETAONRISBCDFGHJKLMPQUVWXYZ./"),
    ("bifid_key", "DBIFHCEGAKLMNOPQRSTUVWXYZ./."),
]

# Generar variantes de digitos para DBBI y FAED con diferentes reglas de "zeroed out"
def make_zeroed_variants(sym_str: str):
    base_digits = "".join(str(ord(c) - ord('a') + 1) for c in sym_str)
    variants = [("no_zero", base_digits)]
    # 1. Reemplazar cada letra 'a'..'i' por '0'
    for ch in "abcdefghi":
        d_ch = str(ord(ch) - ord('a') + 1)
        variants.append((f"zero_sym_{ch}", base_digits.replace(d_ch, "0")))
    # 2. Zero-out en posiciones primas (1-based y 0-based)
    variants.append(("zero_pos_prime1", "".join("0" if is_prime(i+1) else base_digits[i] for i in range(len(base_digits)))))
    variants.append(("zero_pos_prime0", "".join("0" if is_prime(i) else base_digits[i] for i in range(len(base_digits)))))
    # 3. Zero-out en simbolos primos {2,3,5,7} -> {b,c,e,g} (regla fefefe = 101010)
    variants.append(("zero_val_primes", "".join("0" if base_digits[i] in "2357" else base_digits[i] for i in range(len(base_digits)))))
    # 4. Zero-out en posiciones NO coprimas con len(sym_str)
    L = len(base_digits)
    variants.append(("zero_noncoprime", "".join("0" if math.gcd(i+1, L) > 1 else base_digits[i] for i in range(L))))
    return variants

ENGLISH_WORDS = ["THE", "AND", "YOU", "KEY", "SEED", "BTC", "PRIME", "YIN", "YANG", "HALF", "CHOICE", "MATRIX", "DOOR", "WHITE", "RABBIT", "SALVATION", "GOD", "LOVE", "LIGHT", "SECRET"]

vic_interesting = []
for src_name, src_str in [("dbbi", DBBI), ("faed", FAED), ("dbbi_cop72", dbbi_cop_str), ("faed_cop144", faed_cop_str)]:
    for vname, dstr in make_zeroed_variants(src_str):
        for aname, alph in VIC_ALPHABETS:
            for m1, m2 in [("1", "4"), ("4", "1"), ("2", "1"), ("1", "2"), ("2", "4"), ("3", "7"), ("7", "3")]:
                dec = decode_vic_checkerboard(dstr, alph.upper(), m1, m2)
                dec_clean = dec.replace(".", "").replace("/", "")
                test_password(dec, f"vic_{src_name}_{vname}_{aname}_{m1}{m2}")
                test_password(dec.lower(), f"vic_low_{src_name}_{vname}_{aname}_{m1}{m2}")
                test_password(dec_clean.lower(), f"vic_clean_{src_name}_{vname}_{aname}_{m1}{m2}")
                # Buscar palabras en ingles
                hits_w = [w for w in ENGLISH_WORDS if w in dec and len(w) >= 4]
                if len(hits_w) >= 2:
                    vic_interesting.append((f"{src_name}|{vname}|{aname}|{m1},{m2}", hits_w, dec[:70]))

print(f"Variantes VIC con >=2 palabras clave encontradas: {len(vic_interesting)}")
for info, hw, sample in vic_interesting[:10]:
    print(f"  [{info}] {hw} -> {sample}")

# ==============================================================================
# PARTE 3: ESPIRALES DE ULAM GENUINAS (8 SIMETRIAS) SOBRE 14x14, 12x12, 11x11, 7x7
# ==============================================================================
print("\n=== PARTE 3: ESPIRALES DE ULAM GENUINAS (8 SIMETRIAS) ===")
def generate_ulam_coords(n: int, start_r: int, start_c: int, start_dir: int, ccw: bool):
    """Genera las n*n coordenadas de una espiral de Ulam desde (start_r, start_c)."""
    # Direcciones base: 0=Derecha(0,1), 1=Arriba(-1,0), 2=Izquierda(0,-1), 3=Abajo(1,0)
    base_dirs = [(0, 1), (-1, 0), (0, -1), (1, 0)]
    if not ccw:
        # Sentido horario: Derecha, Abajo, Izquierda, Arriba
        base_dirs = [(0, 1), (1, 0), (0, -1), (-1, 0)]
    dirs = [base_dirs[(start_dir + k) % 4] for k in range(4)]
    visited = set()
    coords = []
    r, c = start_r, start_c
    if 0 <= r < n and 0 <= c < n:
        coords.append((r, c))
        visited.add((r, c))
    step_len = 1
    d_idx = 0
    while len(coords) < n * n and step_len <= n * 2:
        for _ in range(2):
            dr, dc = dirs[d_idx % 4]
            for _ in range(step_len):
                r += dr
                c += dc
                if 0 <= r < n and 0 <= c < n and (r, c) not in visited:
                    coords.append((r, c))
                    visited.add((r, c))
            d_idx += 1
        step_len += 1
    return coords

# Reconstruir el tablero 14x14 de Genesis (bits 0/1 y colores Y/B/W/K/F)
def get_genesis_board():
    coords = []
    top, bottom, left, right = 0, 13, 0, 13
    while top <= bottom and left <= right:
        for r in range(top, bottom + 1): coords.append((r, left))
        left += 1
        for c in range(left, right + 1): coords.append((bottom, c))
        bottom -= 1
        if left <= right:
            for r in range(bottom, top - 1, -1): coords.append((r, right))
            right -= 1
        if top <= bottom:
            for c in range(right, left - 1, -1): coords.append((top, c))
            top += 1
    msg = "gsmg.io/theseedisplanted"
    bits = "".join(f"{ord(ch):08b}" for ch in msg) + "0000"
    blue_bytes = {1,2,3,4,6,7,8,11,12,13,14,16,17,20,23}
    bit_grid = [[0]*14 for _ in range(14)]
    col_grid = [["W"]*14 for _ in range(14)]
    for idx, (r, c) in enumerate(coords):
        b = int(bits[idx])
        bit_grid[r][c] = b
        col_grid[r][c] = "K" if b == 1 else "W"
    for k in range(1, 25):
        r, c = coords[k*8 - 1]
        col_grid[r][c] = "B" if k in blue_bytes else "Y"
    col_grid[7][4] = "F" # #FEFEFE en (7,4) 0-based
    return bit_grid, col_grid

bit_grid14, col_grid14 = get_genesis_board()

# Probar las 4 celdas centrales del nido del conejo: (6,6), (6,7), (7,6), (7,7) x 4 direcciones x 2 sentidos = 32 espirales Ulam 14x14
T2 = "matrixsumlist"
T3 = "lastwordsbeforearchichoice"
ulam14_tokens = []

for cr, cc in [(6, 6), (6, 7), (7, 6), (7, 7)]:
    for sdir in range(4):
        for ccw in (True, False):
            ucoords = generate_ulam_coords(14, cr, cc, sdir, ccw)
            # 1. Leer bits 196 en orden Ulam -> 24 bytes ASCII
            ubits = "".join(str(bit_grid14[r][c]) for r, c in ucoords)
            uascii = "".join(chr(int(ubits[k:k+8], 2)) for k in range(0, 192, 8))
            test_password(uascii, f"ulam14_bits_{cr}{cc}_{sdir}_{ccw}")
            # 2. Extraer indices Ulam (1-based y 0-based) de celdas Amarillas y Azules que sean PRIMOS
            y_p1 = [i+1 for i, (r, c) in enumerate(ucoords) if col_grid14[r][c] == "Y" and is_prime(i+1)]
            b_p1 = [i+1 for i, (r, c) in enumerate(ucoords) if col_grid14[r][c] == "B" and is_prime(i+1)]
            tok_yb = "".join(map(str, y_p1 + b_p1))
            tok_by = "".join(map(str, b_p1 + y_p1))
            tok_sum = f"{sum(y_p1)}{sum(b_p1)}"
            for t1 in (tok_yb, tok_by, tok_sum):
                if t1:
                    test_password(t1, "ulam14_yb_direct")
                    for t4 in ("yinyang", "01", "10", ""):
                        test_password(f"{t1}{T2}{T3}{t4}", "ulam14_4part")

# Aplicar las 8 simetrias de Ulam a:
# - 7x7: dbbi[21:70] y diff91[21:70] (49 chars)
# - 8x8: diff91[27:91] (64 chars despues de YOUWON)
# - 11x11: los 121 caracteres en posiciones primas de dbbi+faed (661)
# - 12x12: los 144 caracteres coprimos de faed (phi(570)=144)
combined661 = DBBI + FAED
primes121 = "".join(combined661[i-1] for i in range(1, 662) if is_prime(i))

for grid_name, n, s_data in [
    ("dbbi49", 7, DBBI[21:70]),
    ("diff49", 7, DIFF91[21:70]),
    ("diff64", 8, DIFF91[27:91]),
    ("primes121", 11, primes121),
    ("faed_cop144", 12, faed_cop_str),
]:
    center = (n - 1) // 2
    for sdir in range(4):
        for ccw in (True, False):
            ucoords = generate_ulam_coords(n, center, center, sdir, ccw)
            # Lectura directa e inversa
            sp_read = "".join(s_data[r * n + c] for r, c in ucoords)
            inv_grid = [[""]*n for _ in range(n)]
            for idx, (r, c) in enumerate(ucoords):
                inv_grid[r][c] = s_data[idx]
            inv_read = "".join("".join(row) for row in inv_grid)
            test_password(sp_read, f"ulam_{grid_name}_sp_{sdir}_{ccw}")
            test_password(inv_read, f"ulam_{grid_name}_inv_{sdir}_{ccw}")
            # Si son letras a..i, probar field-decode (int -> hex -> ascii) igual que agda y cfob
            for tag, s_cand in [("sp", sp_read), ("inv", inv_read)]:
                if all('a' <= ch <= 'i' for ch in s_cand):
                    # Con y sin zero-out en primos {b,c,e,g}
                    for ztag, d_cand in [
                        ("raw", s_cand.translate(str.maketrans("abcdefghi", "123456789"))),
                        ("zprimeval", s_cand.translate(str.maketrans("abcdefghi", "100406089"))),
                    ]:
                        hx = hex(int(d_cand))[2:]
                        if len(hx) % 2 == 1: hx = "0" + hx
                        try:
                            raw_bytes = binascii.a2b_hex(hx)
                            pr = sum(32 <= b < 127 for b in raw_bytes) / max(1, len(raw_bytes))
                            if pr > 0.70:
                                print(f"[FIELD DECODE PRINTABLE] {grid_name}_{tag}_{ztag}: {raw_bytes}")
                        except Exception:
                            pass

# ==============================================================================
# PARTE 4: FIELD-DECODE (INT -> HEX -> ASCII) CON INSERCION/REEMPLAZO DE CEROS EN DBBI
# ==============================================================================
print("=== PARTE 4: FIELD-DECODE (ESTILO AGDA/CFOB) CON ZERO-OUT EN DBBI ===")
# En SalPhaseIon, agda (63 chars) y cfob (29 chars) se decodifican con:
# a..i -> 1..9, o -> 0, int(dec_str) -> hex -> ASCII!
# En dbbi (91 chars), ¿que mascara de '0's (zeroed out) produce mayor porcentaje de ASCII imprimible al convertir int(dec_str) -> hex -> ASCII?
dbbi_digits = DBBI.translate(str.maketrans("abcdefghi", "123456789"))

best_field_decodes = []
# Probar mascaras matematicas de zero-out e insercion de '0' en dbbi (91):
masks_to_test = [
    ("none", lambda i, ch: dbbi_digits[i]),
    ("prime_pos_1based", lambda i, ch: "0" if is_prime(i+1) else dbbi_digits[i]),
    ("prime_pos_0based", lambda i, ch: "0" if is_prime(i) else dbbi_digits[i]),
    ("composite_pos_1based", lambda i, ch: "0" if not is_prime(i+1) else dbbi_digits[i]),
    ("mult_7_or_13", lambda i, ch: "0" if math.gcd(i+1, 91) > 1 else dbbi_digits[i]),
    ("coprime_91", lambda i, ch: "0" if math.gcd(i+1, 91) == 1 else dbbi_digits[i]),
    ("mult_2_3_5_7", lambda i, ch: "0" if math.gcd(i+1, 210) > 1 else dbbi_digits[i]),
    ("coprime_210", lambda i, ch: "0" if math.gcd(i+1, 210) == 1 else dbbi_digits[i]),
    ("borrow_rail", lambda i, ch: "0" if (ord(DBBI[i]) - ord('a')) < (ord(M91[i]) - ord('A')) else dbbi_digits[i]),
    ("no_borrow_rail", lambda i, ch: "0" if (ord(DBBI[i]) - ord('a')) >= (ord(M91[i]) - ord('A')) else dbbi_digits[i]),
    ("val_prime_2357", lambda i, ch: "0" if dbbi_digits[i] in "2357" else dbbi_digits[i]),
    ("val_not_prime_2357", lambda i, ch: "0" if dbbi_digits[i] not in "2357" else dbbi_digits[i]),
    ("pos_1_4_21", lambda i, ch: "0" if (i+1) in (1, 4, 21) else dbbi_digits[i]),
]
for sym in "123456789":
    masks_to_test.append((f"sym_{sym}_to_0", lambda i, ch, s=sym: "0" if dbbi_digits[i] == s else dbbi_digits[i]))

for mname, mfunc in masks_to_test:
    s_mod = "".join(mfunc(i, DBBI[i]) for i in range(91))
    for base in (10, 9):
        if base == 9 and "9" in s_mod:
            continue
        val = int(s_mod, base)
        if val == 0:
            continue
        hx = hex(val)[2:]
        if len(hx) % 2 == 1:
            hx = "0" + hx
        raw_b = binascii.a2b_hex(hx)
        pr = sum(32 <= b < 127 for b in raw_b) / max(1, len(raw_b))
        best_field_decodes.append((pr, f"{mname}_base{base}", raw_b))
        if pr >= 0.65:
            test_password(raw_b.decode("latin1"), f"fd_{mname}_b{base}")

best_field_decodes.sort(key=lambda x: x[0], reverse=True)
print("Top 5 Field-Decodes (int -> hex -> ASCII) sobre DBBI con zero-out:")
for pr, name, rb in best_field_decodes[:5]:
    print(f"  {name:28s} | printable={pr:.2f} | {rb[:60]}")

# ==============================================================================
# PARTE 5: DOBLE SHABEF Y COMBINACIONES EN SALPH_INNER Y P32_TRAILING
# ==============================================================================
print("\n=== PARTE 5: DOBLE SHABEF Y POEMA ROSES / HEX COLORES EN SALPH_INNER ===")
salph_tokens = [
    "thispassword", "enter", "enterthispassword", "thispasswordenter",
    "ourfirsthintisyourlastcommand", "fourfirsthintisyourlastcommand",
    "shabefourfirsthintisyourlastcommand", "anstoo", "shabefanstoo",
    "matrixsumlist", "lastwordsbeforearchichoice", "yellowblueprimes", "yinyang",
    "fefefe", "104", "101010", "3f48cc", "fff200", "ed1c24", "ffffff", "000000",
    "rosesarewhitebutoftenredyellowhasanumberandsodoesbluegobacktothefirstpuzzlepiecewithoutfurtheradoitmighthaveshownyouonlyonedoorbewarethattherabbitsnestmaycontainawholelotmorehushhush",
    "gsmg.io/theseedisplanted",
    "GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe",
]

for a in salph_tokens:
    test_password(a, "salph_single")
    ha = hashlib.sha256(a.encode()).hexdigest()
    for b in salph_tokens:
        hb = hashlib.sha256(b.encode()).hexdigest()
        # Doble shabef: sha256(a) + sha256(b) o a + b
        test_password(a + b, "salph_ab")
        test_password(ha + hb, "salph_ha_hb")
        test_password(ha + b, "salph_ha_b")
        test_password(a + hb, "salph_a_hb")

print(f"\nTotal candidatos unicos probados contra los 4 blobs AES (5 modos c/u): {len(tested_passwords)} ({len(tested_passwords)*20} desencripciones AES)")
print(f"Hits reales (>72% ASCII imprimible): {real_hits}")
