# -*- coding: utf-8 -*-
"""
Experimento 9:
Profundizacion del hallazgo de la Espiral de Ulam (15 Primos x 4 Cuadrantes del Tablero 14x14)
y Morse / Transposicion sobre dbbi (91) y faed (570):
1. En el Experimento 8 descubrimos que al extraer los 15 primos (2..47) de la espiral 7x7 de la imagen
   en cada uno de los 4 cuadrantes (TL, TR, BL, BR) del tablero 14x14 y separar por las celdas de color (b/y),
   salen 9 de 11 letras Morse validas: '?DPTRANWEK?' / '?WXEKNADTR?'.
   Aqui inspeccionamos exactamente que ocurre en los 4 cuadrantes bajo las 8 orientaciones de la espiral 7x7,
   y en la espiral 14x14 completa (los 45 primos de 1..196).
2. Aplicamos la espiral de Ulam (7x7, 13x7, 7x13) sobre dbbi (91) para extraer Morse o reordenar antes de shabef.
3. Probamos todos los candidatos resultantes contra los 4 candados AES (salph_inner, p32_trailing, urlblob, cosmic).
"""
import base64
import hashlib
import math
import re
from itertools import permutations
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

ULAM_7x7 = [
    [37, 36, 35, 34, 33, 32, 31],
    [38, 17, 16, 15, 14, 13, 30],
    [39, 18,  5,  4,  3, 12, 29],
    [40, 19,  6,  1,  2, 11, 28],
    [41, 20,  7,  8,  9, 10, 27],
    [42, 21, 22, 23, 24, 25, 26],
    [43, 44, 45, 46, 47, 48, 49],
]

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

QUADRANTS_7x7 = {
    "TL": [[GENESIS_LINES[r][c] for c in range(7)] for r in range(7)],
    "TR": [[GENESIS_LINES[r][c+7] for c in range(7)] for r in range(7)],
    "BL": [[GENESIS_LINES[r+7][c] for c in range(7)] for r in range(7)],
    "BR": [[GENESIS_LINES[r+7][c+7] for c in range(7)] for r in range(7)],
}

# Generar las 8 simetrias diedricas D4 de la matriz ULAM_7x7:
def get_d4_grids(grid):
    N = len(grid)
    res = []
    cur = [row[:] for row in grid]
    for rot in range(4):
        res.append((f"rot{rot*90}", cur))
        res.append((f"rot{rot*90}_flipH", [row[::-1] for row in cur]))
        cur = [[cur[N - 1 - c][r] for c in range(N)] for r in range(N)]
    return res

print("=== 1. INSPECCION DETALLADA DE PRIMOS Y COPRIMOS EN LOS 4 CUADRANTES 7x7 DE GENESIS ===")
for sym_name, ugrid in get_d4_grids(ULAM_7x7):
    pos_map = {}
    for r in range(7):
        for c in range(7):
            pos_map[ugrid[r][c]] = (r, c)
    # Extraer en cada cuadrante los 15 primos (en orden 2..47 y en orden 47..2)
    for dir_label, p_seq in [("asc", [p for p in range(1, 50) if is_prime(p)]), ("desc", [p for p in range(49, 0, -1) if is_prime(p)])]:
        q_strs = {q: "".join(QUADRANTS_7x7[q][pos_map[p][0]][pos_map[p][1]] for p in p_seq) for q in ["TL", "TR", "BL", "BR"]}
        if sym_name == "rot0" and dir_label == "asc":
            for q in ["TL", "TR", "BL", "BR"]:
                print(f"  Cuadrante {q} (15 primos 2..47): {q_strs[q]}  -> chunks b/y: {re.split(r'[by]+', q_strs[q])}")
        # Probar concatenacion continua de los 4 cuadrantes (60 celdas primas en total) antes de partir por b/y!
        for q_order in permutations(["TL", "TR", "BL", "BR"]):
            joined_60 = "".join(q_strs[q] for q in q_order)
            chunks = [c for c in re.split(r"[by]+", joined_60) if c]
            for z_sym, o_sym in [(".", "-"), ("-", ".")]:
                toks = [c.replace("0", z_sym).replace("1", o_sym) for c in chunks]
                dec = decode_morse(toks)
                q_cnt = dec.count("?")
                if q_cnt <= 1:
                    print(f"  [60 Primos continuos | {sym_name} {dir_label} {''.join(q_order)} | 0={z_sym}] ({len(dec)-q_cnt}/{len(dec)} ok) -> '{dec}' | toks={toks}")
                for cand in [dec, dec.replace("?", ""), dec.lower(), dec.replace("?", "").lower()]:
                    test_pw(cand, f"p60_{sym_name}_{dir_label}")

# ¿Que pasa si en los 4 cuadrantes 7x7 tomamos las celdas donde el numero de Ulam NO es primo (o es coprimo con 49/91/30)
# y las celdas PRIMAS actuan como separadores de letra Morse sobre el tablero 14x14?
print("\n=== 2. LAS CELDAS PRIMAS DE LA ESPIRAL COMO SEPARADORES MORSE DEL TABLERO 14x14 ===")
for sym_name, ugrid in get_d4_grids(ULAM_7x7):
    pos_map = {ugrid[r][c]: (r, c) for r in range(7) for c in range(7)}
    for qname, qgrid in QUADRANTS_7x7.items():
        # Recorrer 1..49; si n es primo -> espacio ' '; si no es primo -> valor de la celda ('0'=., '1'=-, b/y=espacio o 1/0)
        for by_mode in ["space", "b1y0", "b0y1"]:
            tokens_0dot = []
            tokens_1dot = []
            cur0, cur1 = [], []
            for n in range(1, 50):
                r, c = pos_map[n]
                cell = qgrid[r][c]
                if is_prime(n) or (by_mode == "space" and cell in "by"):
                    if cur0: tokens_0dot.append("".join(cur0)); cur0 = []
                    if cur1: tokens_1dot.append("".join(cur1)); cur1 = []
                else:
                    if cell in "by":
                        bit = "1" if (cell == "b" and by_mode == "b1y0") or (cell == "y" and by_mode == "b0y1") else "0"
                    else:
                        bit = cell
                    cur0.append("." if bit == "0" else "-")
                    cur1.append("-" if bit == "0" else ".")
            if cur0: tokens_0dot.append("".join(cur0))
            if cur1: tokens_1dot.append("".join(cur1))
            for z_label, toks in [("0dot", tokens_0dot), ("1dot", tokens_1dot)]:
                dec = decode_morse(toks)
                if "?" not in dec and len(dec) >= 5:
                    print(f"  [Cuadrante {qname} | {sym_name} | {by_mode} | {z_label}] SIN '?': '{dec}'")
                test_pw(dec.replace("?", ""), f"quad_psep_{qname}_{sym_name}_{by_mode}_{z_label}")
                test_pw(dec.replace("?", "").lower(), f"quad_psep_low_{qname}_{sym_name}_{by_mode}_{z_label}")

# ==============================================================================
# 3. ESPIRAL DE ULAM SOBRE DBBI (91) Y FAED (570): MORSE EN LOS INDICES PRIMOS Y COPRIMOS
# ==============================================================================
print("\n=== 3. CODIGO MORSE EXTRAIDO DE LOS INDICES PRIMOS Y COPRIMOS DE DBBI (91) Y FAED (570) ===")
# En DBBI (91 caracteres, indices 1..91):
# - Hay 24 indices primos (2, 3, 5, ..., 89). ¡OJO: 24 indices primos en 1..91, igual que las 24 celdas coloreadas (15 azules + 9 amarillas) del tablero 14x14!
# - Vamos a verificar eso ahora mismo!
primes_up_to_91 = [n for n in range(1, 92) if is_prime(n)]
print(f"  ¡DESCUBRIMIENTO!: Cantidad de numeros primos en 1..91 (longitud de dbbi) = {len(primes_up_to_91)} (¡EXACTAMENTE 24, igual que las 24 celdas Azul/Amarillo del tablero 14x14!)")
dbbi_at_24_primes = "".join(DBBI[p - 1] for p in primes_up_to_91)
dbbi_at_67_nonprimes = "".join(DBBI[n - 1] for n in range(1, 92) if not is_prime(n))
dbbi_at_72_coprimes = "".join(DBBI[n - 1] for n in range(1, 92) if math.gcd(n, 91) == 1)
dbbi_at_19_noncoprimes = "".join(DBBI[n - 1] for n in range(1, 92) if math.gcd(n, 91) > 1)

print(f"  dbbi en los 24 indices primos (2..89):      {dbbi_at_24_primes}")
print(f"  dbbi en los 67 indices no-primos:           {dbbi_at_67_nonprimes}")
print(f"  dbbi en los 72 indices coprimos con 91:     {dbbi_at_72_coprimes}")
print(f"  dbbi en los 19 indices NO-coprimos con 91:  {dbbi_at_19_noncoprimes}")

# ¡Espera! 24 indices primos en dbbi (1..91) y 24 celdas coloreadas (15 Azules + 9 Amarillas) en el tablero 14x14!
# ¿Que pasa si emparejamos las 24 letras de dbbi_at_24_primes con las 24 celdas coloreadas (Azul/Amarillo) del tablero 14x14?
colored_cells_row_order = [ch for ch in "".join(GENESIS_LINES) if ch in "by"] # 24 celdas ('b' o 'y')
colored_cells_col_order = [GENESIS_LINES[r][c] for c in range(14) for r in range(14) if GENESIS_LINES[r][c] in "by"]

for cname, col_24 in [("row_order", colored_cells_row_order), ("col_order", colored_cells_col_order)]:
    # Separar las 24 letras de dbbi_at_24_primes en las 15 Azules ('b') y las 9 Amarillas ('y')!
    blue_15_chars = "".join(dbbi_at_24_primes[i] for i in range(24) if col_24[i] == "b")
    yellow_9_chars = "".join(dbbi_at_24_primes[i] for i in range(24) if col_24[i] == "y")
    print(f"  [Emparejamiento 24 Primos <-> 24 Colores ({cname})]:")
    print(f"    15 Azules ('b'):   {blue_15_chars} -> digitos: {''.join(str(ord(c)-96) for c in blue_15_chars)}")
    print(f"    9 Amarillas ('y'): {yellow_9_chars} -> digitos: {''.join(str(ord(c)-96) for c in yellow_9_chars)}")

    # Probar shabef sobre todo esto!
    for sub_label, sub_s in [
        ("24_primes", dbbi_at_24_primes),
        ("67_nonprimes", dbbi_at_67_nonprimes),
        ("72_coprimes", dbbi_at_72_coprimes),
        ("19_noncoprimes", dbbi_at_19_noncoprimes),
        (f"blue15_{cname}", blue_15_chars),
        (f"yellow9_{cname}", yellow_9_chars),
        (f"yellow9_blue15_{cname}", yellow_9_chars + blue_15_chars),
        (f"blue15_yellow9_{cname}", blue_15_chars + yellow_9_chars),
    ]:
        test_pw(sub_s, sub_label)
        d_str = "".join(str(ord(c) - 96) for c in sub_s)
        test_pw(d_str, sub_label + "_digits")
        h_str = hex(int(d_str))[2:]
        if len(h_str) % 2 == 1:
            h_str = "0" + h_str
        raw_b = bytes.fromhex(h_str)
        pr = sum(32 <= b < 127 for b in raw_b) / max(1, len(raw_b))
        print(f"    shabef({sub_label:22s}) -> hex={h_str[:36]} | ascii({pr:.0%})={raw_b}")
        if pr >= 0.65:
            txt = raw_b.decode("ascii", errors="ignore")
            test_pw(txt, sub_label + "_shabef")
            test_pw(txt.lower(), sub_label + "_shabef_low")

# ¿Y si las 24 posiciones primas de dbbi (1..91) se reemplazan o ponen a 0 segun las 24 celdas Azul/Amarillo?
# Por ejemplo: en las 24 posiciones primas de dbbi, si la celda coloreada i es Azul ('b') o Amarilla ('y'),
# o si las 24 posiciones primas actuan como separadores de bloques en dbbi para Codigo Morse!
chunks_dbbi_by_prime_idx = []
cur = []
for idx in range(1, 92):
    if is_prime(idx):
        if cur:
            chunks_dbbi_by_prime_idx.append("".join(cur))
            cur = []
    else:
        cur.append(DBBI[idx - 1])
if cur:
    chunks_dbbi_by_prime_idx.append("".join(cur))

print(f"\n  Segmentos de dbbi cortados en los 24 indices primos ({len(chunks_dbbi_by_prime_idx)} segmentos, longitudes {[len(x) for x in chunks_dbbi_by_prime_idx]}):")
# ¡MIRA LAS LONGITUDES DE LOS SEGMENTOS COMPUESTOS ENTRE PRIMOS EN 1..91!:
# Todos los gaps entre primos en 1..91 tienen longitud 1, 3 o 5 (<= 5 simbolos, longitudes validas de Codigo Morse!)
for pred_name, char_pred in [
    ("val_prime_bceg", lambda ch: ch in "bceg"),
    ("val_odd_acegi", lambda ch: ch in "acegi"),
    ("val_le5_abcde", lambda ch: ch in "abcde"),
    ("val_le4_abcd", lambda ch: ch in "abcd"),
]:
    for t_sym, f_sym in [(".", "-"), ("-", ".")]:
        toks = ["".join(t_sym if char_pred(c) else f_sym for c in seg) for seg in chunks_dbbi_by_prime_idx]
        dec = decode_morse(toks)
        valid_r = sum(c != "?" for c in dec) / len(dec)
        print(f"    [Gaps entre primos de dbbi | {pred_name:15s} | T={t_sym}] ({valid_r:.0%} validos): '{dec}'")
        test_pw(dec.replace("?", ""), f"dbbi_pgaps_{pred_name}_{t_sym}")
        test_pw(dec.replace("?", "").lower(), f"dbbi_pgaps_low_{pred_name}_{t_sym}")
        for t4 in ["yinyang", "86", "8686"]:
            test_pw(f"{dec.replace('?', '').lower()}matrixsumlistlastwordsbeforearchichoice{t4}", "cosmic_pgaps")

print(f"\nTotal candidatos unicos probados en Experimento 9: {len(tested)} | Hits AES: {hits}")

