# -*- coding: utf-8 -*-
"""
Experimento 10:
El Descubrimiento de la Coincidencia Exacta:
- Hay EXACTAMENTE 24 numeros primos en 1..91 (la longitud de dbbi).
- Hay EXACTAMENTE 24 celdas coloreadas (15 Azules + 9 Amarillas) en el tablero 14x14 de Genesis.
- Ademas, en los 4 cuadrantes 7x7 de Genesis leidos con la espiral de Ulam 1..49 (en sus 15 primos),
  TR (4 Amarillas) da 4 letras Morse exactas (DPTR / WXEK) y BL (3 Azules + 1 Amarilla) da 5 letras Morse exactas (ANWEK / NADTR).
Vamos a probar exhaustivamente:
1. Emparejar las 24 posiciones primas de dbbi (indices 2,3,5,...,89) con las 24 celdas coloreadas (Azul/Amarillo)
   del tablero 14x14 leido en todos los ordenes posibles (filas, columnas, espiral 14x14 esquina, espiral Ulam 14x14 centro,
   diagonales, serpiente, 4 cuadrantes 7x7):
   - Poner a '0' en dbbi las 15 posiciones Azules, o las 9 Amarillas, o las 24 coloreadas, antes de shabef.
   - Reemplazar en dbbi las 24 posiciones primas por '0'/'1' segun Azul/Amarillo.
   - Extraer de dbbi las 15 letras Azules y las 9 Amarillas en todos los ordenes geometricos.
2. Analizar el mismo fenomeno en la espiral de Ulam 14x14 (1..196, que tiene 45 primos) y en faed (570, que tiene 104 primos).
"""
import base64
import hashlib
import math
import re
from pathlib import Path
from Crypto.Cipher import AES

BASE_DIR = Path("puzzles/gsmg_5btc")
wt = (BASE_DIR / "hj_docs_WALKTHROUGH.md").read_text(encoding="utf-8")
at = (BASE_DIR / "hj_content_attempts.js").read_text(encoding="utf-8")

DBBI = re.search(r"\b(dbbi[a-i]{87})\b", wt + "\n" + at).group(1)
FAED = re.search(r"\b(faed[a-i]{566})\b", wt + "\n" + at).group(1)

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

tested = set()
hits = 0

def test_pw(s: str, label: str):
    global hits
    if not s or s in tested:
        return
    tested.add(s)
    b_utf8 = s.encode("utf-8", errors="ignore")
    for mode, pwb in [
        ("ascii", b_utf8),
        ("sha256_hex", hashlib.sha256(b_utf8).hexdigest().encode("ascii")),
        ("sha256_raw", hashlib.sha256(b_utf8).digest()),
    ]:
        for bname, (salt, ct) in BLOBS.items():
            key, iv = evp_bytes_to_key(pwb, salt)
            pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
            pad = pt[-1]
            if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
                body = pt[:-pad]
                pr = sum(32 <= b < 127 or b in (9, 10, 13) for b in body) / max(1, len(body))
                if pr >= 0.70:
                    print(f"[!!! AES HIT !!!] {bname} | {label} ({mode}): {s[:70]} -> {body[:90]}")
                    hits += 1

def is_prime(n: int) -> bool:
    if n < 2:
        return False
    for k in range(2, int(n**0.5) + 1):
        if n % k == 0:
            return False
    return True

GENESIS_LINES = [
    "00110b0010110y",
    "11b1001110b011",
    "1101110b001001",
    "0110b000011101",
    "0b1000110y0110",
    "100110y010y011",
    "100b1100010y00",
    "b11000000010y0",
    "00011b0111110b",
    "11b111y0110001",
    "1101000y011011",
    "11110010b01100",
    "0b0111010y0110",
    "01b0110110b011",
]

# Generar todos los recorridos posibles del tablero 14x14 para ordenar las 24 celdas coloreadas ('b'/'y'):
def get_14x14_traversals():
    travs = {}
    # 1. Filas LR y RL, TB y BT
    travs["rows_LR_TB"] = [(r, c) for r in range(14) for c in range(14)]
    travs["rows_RL_TB"] = [(r, c) for r in range(14) for c in range(13, -1, -1)]
    travs["rows_LR_BT"] = [(r, c) for r in range(13, -1, -1) for c in range(14)]
    travs["rows_RL_BT"] = [(r, c) for r in range(13, -1, -1) for c in range(13, -1, -1)]
    # 2. Columnas TB y BT, LR y RL
    travs["cols_TB_LR"] = [(r, c) for c in range(14) for r in range(14)]
    travs["cols_BT_LR"] = [(r, c) for c in range(14) for r in range(13, -1, -1)]
    travs["cols_TB_RL"] = [(r, c) for c in range(13, -1, -1) for r in range(14)]
    travs["cols_BT_RL"] = [(r, c) for c in range(13, -1, -1) for r in range(13, -1, -1)]
    # 3. Serpiente (boustrophedon)
    travs["snake_rows"] = [(r, c if r % 2 == 0 else 13 - c) for r in range(14) for c in range(14)]
    travs["snake_cols"] = [(r if c % 2 == 0 else 13 - r, c) for c in range(14) for r in range(14)]
    # 4. Espiral Genesis (esquina hacia adentro y centro hacia afuera)
    sp = []
    top, bottom, left, right = 0, 13, 0, 13
    while top <= bottom and left <= right:
        for r in range(top, bottom + 1): sp.append((r, left))
        left += 1
        for c in range(left, right + 1): sp.append((bottom, c))
        bottom -= 1
        if left <= right:
            for r in range(bottom, top - 1, -1): sp.append((r, right))
            right -= 1
        if top <= bottom:
            for c in range(right, left - 1, -1): sp.append((top, c))
            top += 1
    travs["spiral_in"] = sp
    travs["spiral_out"] = sp[::-1]
    return travs

PRIMES_24 = [p for p in range(1, 92) if is_prime(p)] # 24 indices primos (1-based) en dbbi (1..91)
PRIME_SET_0 = {p - 1 for p in PRIMES_24}             # 0-based

def shabef_check(d_str: str, label: str):
    if not d_str or int(d_str) == 0:
        return
    h = hex(int(d_str))[2:]
    if len(h) % 2 == 1:
        h = "0" + h
    raw = bytes.fromhex(h)
    pr = sum(32 <= b < 127 for b in raw) / max(1, len(raw))
    alnum = sum((48 <= b <= 57) or (65 <= b <= 90) or (97 <= b <= 122) or b == 32 for b in raw) / max(1, len(raw))
    if pr >= 0.72 or alnum >= 0.68:
        txt = raw.decode("ascii", errors="ignore")
        print(f"  [SHABEF HIT] {label:45s} (pr={pr:.2f}, alnum={alnum:.2f}): {txt}")
        test_pw(txt, label)
        test_pw(txt.lower(), label + "_low")
        for t4 in ["yinyang", "86", "8686"]:
            test_pw(f"{txt.lower()}matrixsumlistlastwordsbeforearchichoice{t4}", label + "_cosmic")

print("=== 1. EMPAREJAMIENTO DE LOS 24 PRIMOS DE DBBI CON LAS 24 CELDAS AZUL/AMARILLO DE GENESIS ===")
base_digits_dbbi = [str(ord(c) - 96) for c in DBBI]

# Caso A: Poner a '0' todos los 24 indices primos de dbbi, o todos los 67 compuestos, o los 19 no-coprimos:
for mask_name, zero_set in [
    ("zero_24primes_1based", {p - 1 for p in PRIMES_24}),
    ("zero_24primes_0based", {p for p in PRIMES_24 if p < 91}),
    ("zero_67nonprimes_1based", {i for i in range(91) if (i + 1) not in PRIMES_24}),
    ("zero_19noncoprimes_1based", {i for i in range(91) if math.gcd(i + 1, 91) > 1}),
    ("zero_72coprimes_1based", {i for i in range(91) if math.gcd(i + 1, 91) == 1}),
]:
    mod_d = "".join("0" if i in zero_set else base_digits_dbbi[i] for i in range(91))
    shabef_check(mod_d, f"dbbi_{mask_name}")
    # Tambien por filas de 13 (7x13) y de 7 (13x7):
    by13 = b"".join(bytes.fromhex(hex(int(mod_d[i:i+13]))[2:].zfill((len(hex(int(mod_d[i:i+13]))[2:])+1)//2*2)) for i in range(0, 91, 13) if int(mod_d[i:i+13]) > 0)
    pr13 = sum(32 <= b < 127 for b in by13) / max(1, len(by13))
    if pr13 >= 0.72:
        print(f"  [BY13 HIT] {mask_name}: {by13}")

# Caso B: Usar el orden de las 24 celdas coloreadas ('b'/'y') en el tablero 14x14 para decidir cuales de los 24 primos de dbbi se ponen a '0'!
for tname, coords in get_14x14_traversals().items():
    col24 = [GENESIS_LINES[r][c] for r, c in coords if GENESIS_LINES[r][c] in "by"]
    # 1) Poner a '0' en dbbi los primos donde col24[k] == 'b' (15 azules) o 'y' (9 amarillas)
    for target_col in ("b", "y"):
        zero_idx_1 = {PRIMES_24[k] - 1 for k in range(24) if col24[k] == target_col}
        mod_d1 = "".join("0" if i in zero_idx_1 else base_digits_dbbi[i] for i in range(91))
        shabef_check(mod_d1, f"dbbi_zero_{target_col}_{tname}")
        # Y eliminando esos caracteres en vez de ponerlos a '0':
        del_d1 = "".join(base_digits_dbbi[i] for i in range(91) if i not in zero_idx_1)
        shabef_check(del_d1, f"dbbi_del_{target_col}_{tname}")
    # 2) Extraer los 15 primos Azules y 9 primos Amarillos en este recorrido:
    b15_d = "".join(base_digits_dbbi[PRIMES_24[k] - 1] for k in range(24) if col24[k] == "b")
    y9_d  = "".join(base_digits_dbbi[PRIMES_24[k] - 1] for k in range(24) if col24[k] == "y")
    shabef_check(b15_d, f"b15_{tname}")
    shabef_check(y9_d, f"y9_{tname}")
    shabef_check(y9_d + b15_d, f"y9_b15_{tname}")
    shabef_check(b15_d + y9_d, f"b15_y9_{tname}")

# ==============================================================================
# 2. LA ESPIRAL DE ULAM 14x14 COMPLETA (1..196) SOBRE EL TABLERO GENESIS 14x14
# ==============================================================================
print("\n=== 2. ESPIRAL DE ULAM 14x14 (1..196) SOBRE EL TABLERO GENESIS: MORSE Y PRIMOS AZUL/AMARILLO ===")
# Construir la espiral de Ulam 14x14 (con 1 en los 4 centros posibles: (6,6), (6,7), (7,6), (7,7))
def build_ulam_even(N, start_r, start_c, dr_init, dc_init, turn_dir):
    # turn_dir: +1 (antihorario) o -1 (horario)
    # dirs en orden horario: R(0,1), D(1,0), L(0,-1), U(-1,0)
    dirs = [(0, 1), (1, 0), (0, -1), (-1, 0)]
    d_idx = dirs.index((dr_init, dc_init))
    r, c = start_r, start_c
    coords = []
    step_len = 1
    while len(coords) < N * N:
        for _ in range(2):
            dr, dc = dirs[d_idx]
            for _ in range(step_len):
                if 0 <= r < N and 0 <= c < N:
                    coords.append((r, c))
                    if len(coords) == N * N:
                        return coords
                r += dr
                c += dc
            d_idx = (d_idx + turn_dir) % 4
        step_len += 1
    return coords

MORSE_TO_CHAR = {
    ".-": "A", "-...": "B", "-.-.": "C", "-..": "D", ".": "E",
    "..-.": "F", "--.": "G", "....": "H", "..": "I", ".---": "J",
    "-.-": "K", ".-..": "L", "--": "M", "-.": "N", "---": "O",
    ".--.": "P", "--.-": "Q", ".-.": "R", "...": "S", "-": "T",
    "..-": "U", "...-": "V", ".--": "W", "-..-": "X", "-.--": "Y",
    "--..": "Z",
    "-----": "0", ".----": "1", "..---": "2", "...--": "3", "....-": "4",
    ".....": "5", "-....": "6", "--...": "7", "---..": "8", "----.": "9",
}

def decode_morse(tokens):
    return "".join(MORSE_TO_CHAR.get(t, "?") for t in tokens if t)

for sr, sc in [(6, 6), (6, 7), (7, 6), (7, 7)]:
    for dr, dc in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
        for tdir in (-1, 1):
            coords_196 = build_ulam_even(14, sr, sc, dr, dc, tdir)
            # 1) ¿Que numeros de la espiral 1..196 caen sobre las 15 celdas Azules ('b') y las 9 Amarillas ('y')?
            y_nums = [i + 1 for i, (r, c) in enumerate(coords_196) if GENESIS_LINES[r][c] == "y"]
            b_nums = [i + 1 for i, (r, c) in enumerate(coords_196) if GENESIS_LINES[r][c] == "b"]
            y_primes = [n for n in y_nums if is_prime(n)]
            b_primes = [n for n in b_nums if is_prime(n)]
            # Probar la concatenacion de los primos amarillos y azules en esta espiral!
            yb_s = "".join(str(n) for n in y_primes + b_primes)
            by_s = "".join(str(n) for n in b_primes + y_primes)
            all_p_sorted = "".join(str(n) for n in sorted(y_primes + b_primes))
            for cand in (yb_s, by_s, all_p_sorted):
                test_pw(cand, "ulam14_yb_primes")
                for t4 in ("yinyang", "86", "8686"):
                    test_pw(f"{cand}matrixsumlistlastwordsbeforearchichoice{t4}", "cosmic_ulam14_yb")

            # 2) Recorrer toda la espiral 1..196 y cortar en las 24 celdas coloreadas ('b'/'y') para decodificar Morse!
            seq_196 = "".join(GENESIS_LINES[r][c] for r, c in coords_196)
            chunks = [ck for ck in re.split(r"[by]+", seq_196) if ck]
            for z_sym, o_sym in [(".", "-"), ("-", ".")]:
                toks = [ck.replace("0", z_sym).replace("1", o_sym) for ck in chunks]
                dec = decode_morse(toks)
                valid_r = sum(ch != "?" for ch in dec) / max(1, len(dec))
                if valid_r >= 0.70:
                    print(f"  [Espiral 14x14 ({sr},{sc}) dir=({dr},{dc}) t={tdir} | 0={z_sym}] ({valid_r:.0%} ok): '{dec}'")
                test_pw(dec.replace("?", ""), "ulam14_morse_by")
                test_pw(dec.replace("?", "").lower(), "ulam14_morse_by_low")

            # 3) Tomar SOLO los 45 numeros primos de 1..196 a lo largo de la espiral 14x14 y cortar por 'b'/'y':
            seq_45p = "".join(GENESIS_LINES[coords_196[n - 1][0]][coords_196[n - 1][1]] for n in range(1, 197) if is_prime(n))
            chunks_p = [ck for ck in re.split(r"[by]+", seq_45p) if ck]
            if len(chunks_p) >= 3:
                for z_sym, o_sym in [(".", "-"), ("-", ".")]:
                    toks = [ck.replace("0", z_sym).replace("1", o_sym) for ck in chunks_p]
                    dec = decode_morse(toks)
                    valid_r = sum(ch != "?" for ch in dec) / max(1, len(dec))
                    if valid_r >= 0.80:
                        print(f"  [45 Primos Espiral 14x14 ({sr},{sc}) dir=({dr},{dc}) t={tdir} | 0={z_sym}] ({valid_r:.0%} ok): '{dec}' (toks={toks})")
                    test_pw(dec.replace("?", ""), "ulam14_45p_morse")
                    test_pw(dec.replace("?", "").lower(), "ulam14_45p_morse_low")
                    for t4 in ("yinyang", "86", "8686"):
                        test_pw(f"{dec.replace('?', '').lower()}matrixsumlistlastwordsbeforearchichoice{t4}", "cosmic_ulam14_45p")

print(f"\nTotal candidatos unicos probados en Experimento 10: {len(tested)} | Hits AES: {hits}")

