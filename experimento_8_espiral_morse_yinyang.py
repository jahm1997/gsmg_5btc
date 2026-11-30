# -*- coding: utf-8 -*-
"""
Experimento 8:
1. Paso 1 (Hipotesis del Usuario): Codigo Morse desde la Espiral de Ulam (primos y coprimos):
   - Espiral 7x7 (numeros 1..49, exacto a la imagen del usuario) y 14x14 (numeros 1..196).
   - Mapeo de Primos / Compuestos / Coprimos (con 49, 91, 196, 570) a '.' y '-'.
   - Cortes de letra Morse por:
     a) Esquinas / segmentos rectos de la espiral de Ulam (longitudes 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 6).
     b) Anillos / capas concentricas de la espiral (1, 8, 16, 24, ...).
     c) Filas y columnas de la matriz de la espiral de Ulam.
     d) Celdas coloreadas (Azul/Amarillo) en el tablero 14x14 y en sus 4 cuadrantes 7x7.
     e) Los primos como separadores de las rachas de compuestos (y viceversa).
2. Paso 2: Cruce de las 4 cadenas Yin-Yang de 14 letras en a..i (de las 86 Negras y 86 Blancas)
   como llave Vigenere/Beaufort/XOR/Modulo-9 contra dbbi (91) y faed (570) antes de shabef.
3. Paso 3: Validacion de todos los resultados contra los 4 candados AES (salph_inner, p32_trailing, urlblob, cosmic).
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

# ==============================================================================
# 1. CONSTRUCCION EXACTA DE LA ESPIRAL DE ULAM 7x7 DE LA IMAGEN DEL USUARIO
# ==============================================================================
# En la imagen subida por el usuario:
# Fila 0: 37 36 35 34 33 32 31
# Fila 1: 38 17 16 15 14 13 30
# Fila 2: 39 18  5  4  3 12 29
# Fila 3: 40 19  6  1  2 11 28
# Fila 4: 41 20  7  8  9 10 27
# Fila 5: 42 21 22 23 24 25 26
# Fila 6: 43 44 45 46 47 48 49
ULAM_7x7 = [
    [37, 36, 35, 34, 33, 32, 31],
    [38, 17, 16, 15, 14, 13, 30],
    [39, 18,  5,  4,  3, 12, 29],
    [40, 19,  6,  1,  2, 11, 28],
    [41, 20,  7,  8,  9, 10, 27],
    [42, 21, 22, 23, 24, 25, 26],
    [43, 44, 45, 46, 47, 48, 49],
]

# Segmentos rectos entre giros (esquinas) de la espiral 1..49:
# 1->2 (1), 2->3 (1), 3->5 (2), 5->7 (2), 7->10 (3), 10->13 (3), 13->17 (4), 17->21 (4),
# 21->26 (5), 26->31 (5), 31->37 (6), 37->43 (6), 43->49 (6)
# O incluyendo los segmentos inclusivos/exclusivos de esquina:
ULAM_SEGMENTS_EXCLUSIVE = [
    [1], [2], [3, 4], [5, 6], [7, 8, 9], [10, 11, 12],
    [13, 14, 15, 16], [17, 18, 19, 20],
    [21, 22, 23, 24, 25], [26, 27, 28, 29, 30],
    [31, 32, 33, 34, 35, 36], [37, 38, 39, 40, 41, 42],
    [43, 44, 45, 46, 47, 48, 49]
]
# Y agrupando de a 2 tramos por longitud L=1,2,3,4,5,6:
ULAM_SEGMENTS_BY_LEN = [
    [1, 2],
    [3, 4, 5, 6],
    [7, 8, 9, 10, 11, 12],
    [13, 14, 15, 16, 17, 18, 19, 20],
    [21, 22, 23, 24, 25, 26, 27, 28, 29, 30],
    [31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42],
    [43, 44, 45, 46, 47, 48, 49]
]

print("=== 1. PASO 1: CODIGO MORSE DESDE LA ESPIRAL DE ULAM 7x7 (PRIMOS Y COPRIMOS) ===")

# Condiciones aritmeticas para cada numero n en 1..49:
PREDICATES_49 = {
    "prime": lambda n: is_prime(n),
    "prime_or_1": lambda n: n == 1 or is_prime(n),
    "coprime_49": lambda n: math.gcd(n, 49) == 1,     # No multiplo de 7
    "coprime_91": lambda n: math.gcd(n, 91) == 1,     # No multiplo de 7 ni 13
    "coprime_30": lambda n: math.gcd(n, 30) == 1,     # No multiplo de 2, 3, 5 (primos salvo 2,3,5 y 1,49)
    "coprime_210": lambda n: math.gcd(n, 210) == 1,   # Coprimo con 2*3*5*7
    "coprime_570": lambda n: math.gcd(n, 570) == 1,   # Coprimo con 2*3*5*19
}

morse_candidates = set()

def register_morse_candidate(dec: str, tag: str):
    if not dec:
        return
    clean = dec.replace("?", "")
    if len(clean) >= 3:
        morse_candidates.add((clean, tag))
        morse_candidates.add((clean.lower(), tag + "_low"))
        test_pw(clean, tag)
        test_pw(clean.lower(), tag + "_low")
    if "?" not in dec and len(dec) >= 3:
        print(f"  [MORSE EXACTO sin '?'] {tag:40s} -> '{dec}'")

# 1A. Por filas y por columnas de la matriz 7x7 de Ulam
for pname, pred in PREDICATES_49.items():
    for t_sym, f_sym in [(".", "-"), ("-", ".")]:
        # Filas 7x7 (cada fila tiene 7 numeros -> si filtramos solo primos/coprimos o si separamos por compuestos)
        # Modo 1: En cada fila, los numeros que cumplen `pred` se mapean por paridad/primalidad, o los que NO cumplen cortan letra!
        row_strs = ["".join(t_sym if pred(n) else f_sym for n in row) for row in ULAM_7x7]
        col_strs = ["".join(t_sym if pred(ULAM_7x7[r][c]) else f_sym for r in range(7)) for c in range(7)]
        # Si en cada fila cortamos por f_sym (rachas de t_sym) o cortamos las 49 posiciones cuando aparece un primo:
        full_spiral_49 = "".join(t_sym if pred(n) else f_sym for n in range(1, 50))
        full_rows_49 = "".join(row_strs)
        full_cols_49 = "".join(col_strs)

        # Tramos rectos de la espiral (13 tramos de longitudes 1..7, donde longitudes <= 5 son Morse directos!)
        seg_toks = ["".join(t_sym if pred(n) else f_sym for n in seg) for seg in ULAM_SEGMENTS_EXCLUSIVE]
        dec_seg = decode_morse(seg_toks)
        register_morse_candidate(dec_seg, f"ulam7_seg_{pname}_{t_sym}")
        # Primeros 10 tramos (longitudes 1,1,2,2,3,3,4,4,5,5 -> todos <= 5 simbolos Morse!)
        dec_seg10 = decode_morse(seg_toks[:10])
        register_morse_candidate(dec_seg10, f"ulam7_seg10_{pname}_{t_sym}")

        # Rachas a lo largo de la espiral 1..49:
        # ¿Que pasa si en la espiral 1..49, los PRIMOS son '.' y los COPRIMOS COMPUESTOS son '-', y los NO-COPRIMOS son espacio?
        pass

# 1B. Modelo Tricotomico (3 estados naturales para Morse: '.', '-', y ' ' separador de letra!):
# En la teoria de numeros sobre una espiral de primos y coprimos hay EXACTAMENTE 3 clases de numeros respecto a M:
#   Clase 1: Primos (p)
#   Clase 2: Compuestos Coprimos con M (gcd(n, M) == 1 y no primo, incluyendo 1)
#   Clase 3: No-Coprimos con M (gcd(n, M) > 1 y no primo, o todos los que dividen factores de M)
# ¡MIRA QUE BRUTAL! El Codigo Morse necesita 3 simbolos ('.', '-', y espacio ' '), y "primos y coprimos" define EXACTAMENTE 3 conjuntos disjuntos!
print("\n=== 2. MODELO TRICOTOMICO NATURAL: {PRIMOS, COPRIMOS-COMPUESTOS, NO-COPRIMOS} -> {'.', '-', ESPACIO} ===")

MODULI = [6, 10, 14, 15, 21, 30, 35, 42, 49, 70, 77, 91, 105, 196, 210, 570]
from itertools import permutations

for M in MODULI:
    # Clasificar cada n en 0 (Primo), 1 (Compuesto coprimo con M, o 1), 2 (No coprimo con M)
    def classify_n(n, mod=M):
        if is_prime(n):
            return 0
        elif math.gcd(n, mod) == 1:
            return 1
        else:
            return 2

    # Tambien variante donde 1 es separador o donde 'Primo coprimo', 'Primo factor de M', 'Compuesto'
    for seq_name, num_seq in [
        ("spiral_1_49", list(range(1, 50))),
        ("spiral_49_1", list(range(49, 0, -1))),
        ("ulam7_rows", [n for row in ULAM_7x7 for n in row]),
        ("ulam7_cols", [ULAM_7x7[r][c] for c in range(7) for r in range(7)]),
        ("spiral_1_91", list(range(1, 92))),
        ("spiral_1_196", list(range(1, 197))),
    ]:
        classes = [classify_n(n) for n in num_seq]
        # Asignar (0, 1, 2) a las 6 permutaciones de ('.', '-', ' ')
        for perm in permutations([".", "-", " "]):
            morse_str = "".join(perm[c] for c in classes)
            tokens = [t for t in morse_str.split(" ") if t]
            if not tokens:
                continue
            dec = decode_morse(tokens)
            valid_ratio = sum(ch != "?" for ch in dec) / len(dec)
            if valid_ratio >= 0.80 and len(dec) >= 4:
                tag = f"tri_{seq_name}_M{M}_{perm[0]}{perm[1]}{perm[2]}".replace(" ", "_")
                if "?" not in dec:
                    print(f"  [TRICOTOMIA EXACTA] {tag:38s} -> '{dec}' (tokens={tokens[:8]})")
                elif valid_ratio >= 0.90:
                    print(f"  [TRICOTOMIA {valid_ratio:.0%}]   {tag:38s} -> '{dec}'")
                register_morse_candidate(dec, tag)

# ==============================================================================
# 3. ESPIRAL DE ULAM SOBRE EL TABLERO 14x14 Y SUS 4 CUADRANTES 7x7
# ==============================================================================
print("\n=== 3. ESPIRAL DE ULAM SOBRE EL TABLERO 14x14 Y CUADRANTES 7x7 ===")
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

# Mapear pos[n] = (r, c) en ULAM_7x7 para n = 1..49
POS_ULAM7 = {}
for r in range(7):
    for c in range(7):
        POS_ULAM7[ULAM_7x7[r][c]] = (r, c)

# Extraer los 4 cuadrantes 7x7 del tablero 14x14 de Genesis:
QUADRANTS_7x7 = {
    "TL": [[GENESIS_LINES[r][c] for c in range(7)] for r in range(7)],
    "TR": [[GENESIS_LINES[r][c+7] for c in range(7)] for r in range(7)],
    "BL": [[GENESIS_LINES[r+7][c] for c in range(7)] for r in range(7)],
    "BR": [[GENESIS_LINES[r+7][c+7] for c in range(7)] for r in range(7)],
}

for qname, qgrid in QUADRANTS_7x7.items():
    # Recorrer el cuadrante siguiendo el orden exacto 1..49 de la espiral de la imagen:
    seq_1_49 = "".join(qgrid[POS_ULAM7[n][0]][POS_ULAM7[n][1]] for n in range(1, 50))
    # Cortar por celdas coloreadas ('b'/'y') o por primos!
    chunks_by = re.split(r"[by]+", seq_1_49)
    for z_sym, o_sym in [(".", "-"), ("-", ".")]:
        toks = [c.replace("0", z_sym).replace("1", o_sym) for c in chunks_by if c]
        dec = decode_morse(toks)
        print(f"  [Cuadrante {qname} espiral 1..49 cortado por b/y | 0={z_sym}] -> '{dec}'")
        register_morse_candidate(dec, f"quad_{qname}_by_{z_sym}")

    # ¿Y si solo tomamos los numeros PRIMOS (o COPRIMOS) de la espiral 1..49 en cada cuadrante, y luego ponemos los 4 cuadrantes en linea?
    pass

# Poner los 4 cuadrantes 7x7 en linea (TL + TR + BL + BR) leidos en espiral 1..49:
for order_name, q_order in [
    ("TL_TR_BL_BR", ["TL", "TR", "BL", "BR"]),
    ("TL_BL_TR_BR", ["TL", "BL", "TR", "BR"]),
    ("TL_TR_BR_BL", ["TL", "TR", "BR", "BL"]),
]:
    full_196 = "".join(
        "".join(QUADRANTS_7x7[q][POS_ULAM7[n][0]][POS_ULAM7[n][1]] for n in range(1, 50))
        for q in q_order
    )
    # Cortar por b/y:
    chunks = re.split(r"[by]+", full_196)
    for z_sym, o_sym in [(".", "-"), ("-", ".")]:
        toks = [c.replace("0", z_sym).replace("1", o_sym) for c in chunks if c]
        dec = decode_morse(toks)
        register_morse_candidate(dec, f"4quads_{order_name}_{z_sym}")

    # Filtrar solo posiciones donde n (1..49) es PRIMO en cada cuadrante, y mapear 0/1/b/y:
    primes_in_quads = []
    for q in q_order:
        p_str = "".join(QUADRANTS_7x7[q][POS_ULAM7[n][0]][POS_ULAM7[n][1]] for n in range(1, 50) if is_prime(n))
        primes_in_quads.append(p_str)
    # En cada cuadrante hay 15 primos (2,3,5,7,11,13,17,19,23,29,31,37,41,43,47)
    for z_sym, o_sym in [(".", "-"), ("-", ".")]:
        # Cortar cada cuadrante de 15 primos por b/y
        all_toks = []
        for p_str in primes_in_quads:
            for c in re.split(r"[by]+", p_str):
                if c:
                    all_toks.append(c.replace("0", z_sym).replace("1", o_sym))
        dec = decode_morse(all_toks)
        print(f"  [15 Primos x 4 Cuadrantes ({order_name}) | 0={z_sym}] -> '{dec}'")
        register_morse_candidate(dec, f"primes4q_{order_name}_{z_sym}")

# ==============================================================================
# 4. PASO 2: CRUCE DE LAS 4 LLAVES YIN-YANG DE 14 LETRAS EN a..i CONTRA DBBI Y FAED
# ==============================================================================
print("\n=== 4. PASO 2: CRUCE VIGENERE / BEAUFORT BASE-9 DE LAS 4 LLAVES YIN-YANG (86/86) CONTRA DBBI Y FAED ===")

K_ROWS = "58765643787767"
K_COLS = "78597535657667"
W86_ROWS = "74677689546665"
W86_COLS = "64646797774775"
W85_ROWS = "74677688546665"
W85_COLS = "64645797774775"

YIN_YANG_KEYS_DIGITS = {
    "K_ROWS": [int(c) for c in K_ROWS],
    "K_COLS": [int(c) for c in K_COLS],
    "W86_ROWS": [int(c) for c in W86_ROWS],
    "W86_COLS": [int(c) for c in W86_COLS],
    "W85_ROWS": [int(c) for c in W85_ROWS],
    "W85_COLS": [int(c) for c in W85_COLS],
    "K_FULL28": [int(c) for c in K_ROWS + K_COLS],
    "W86_FULL28": [int(c) for c in W86_ROWS + W86_COLS],
    "KW_ROWS28": [int(c) for c in K_ROWS + W86_ROWS],
    "KW_COLS28": [int(c) for c in K_COLS + W86_COLS],
    "KW_FULL56": [int(c) for c in K_ROWS + K_COLS + W86_ROWS + W86_COLS],
    "ULAM_PRIMES": [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47],
    "COPRIMES_91": [n for n in range(1, 92) if math.gcd(n, 91) == 1],
}

def shabef_decode(digits):
    s = "".join(str(d) for d in digits)
    if not s or int(s) == 0:
        return b""
    val = int(s)
    h = hex(val)[2:]
    if len(h) % 2 == 1:
        h = "0" + h
    return bytes.fromhex(h)

def check_bytes(raw: bytes, label: str):
    if not raw:
        return
    pr = sum(32 <= b < 127 for b in raw) / len(raw)
    alnum = sum(
        (48 <= b <= 57) or (65 <= b <= 90) or (97 <= b <= 122) or b == 32
        for b in raw
    ) / len(raw)
    if pr >= 0.75 or alnum >= 0.70:
        txt = raw.decode("ascii", errors="ignore")
        print(f"  [SHABEF LEGIBLE] {label:42s} (pr={pr:.2f}, alnum={alnum:.2f}): {txt[:70]}")
        test_pw(txt, label)
        test_pw(txt.lower(), label + "_low")

for bname, blk in [("dbbi", DBBI), ("faed", FAED)]:
    c_vals = [ord(ch) - ord("a") + 1 for ch in blk] # 1..9
    for kname, key in YIN_YANG_KEYS_DIGITS.items():
        klen = len(key)
        # Probar operaciones en mod 9 (resultados 1..9 y 0..8) y en mod 10 (resultados 0..9):
        ops = {
            "sub_mod9_1_9": [((c - key[i % klen] - 1) % 9) + 1 for i, c in enumerate(c_vals)],
            "add_mod9_1_9": [((c + key[i % klen] - 1) % 9) + 1 for i, c in enumerate(c_vals)],
            "beau_mod9_1_9": [((key[i % klen] - c - 1) % 9) + 1 for i, c in enumerate(c_vals)],
            "sub_mod9_0_8": [(c - key[i % klen]) % 9 for i, c in enumerate(c_vals)],
            "add_mod9_0_8": [(c + key[i % klen]) % 9 for i, c in enumerate(c_vals)],
            "sub_mod10": [(c - key[i % klen]) % 10 for i, c in enumerate(c_vals)],
            "add_mod10": [(c + key[i % klen]) % 10 for i, c in enumerate(c_vals)],
            "beau_mod10": [(key[i % klen] - c) % 10 for i, c in enumerate(c_vals)],
            "xor_mod10": [(c ^ key[i % klen]) % 10 for i, c in enumerate(c_vals)],
        }
        for op_name, out_digits in ops.items():
            # 1) Shabef directo sobre todo el bloque transformado
            raw = shabef_decode(out_digits)
            check_bytes(raw, f"{bname}_{kname}_{op_name}")
            # 2) Shabef en base 9 -> int -> hex
            if all(0 <= d < 9 for d in out_digits):
                val9 = 0
                for d in out_digits:
                    val9 = val9 * 9 + d
                h9 = hex(val9)[2:]
                if len(h9) % 2 == 1:
                    h9 = "0" + h9
                check_bytes(bytes.fromhex(h9), f"{bname}_{kname}_{op_name}_base9")
            # 3) Para dbbi (91 = 7x13 o 13x7), probar shabef por fila de 13 o de 7
            if bname == "dbbi":
                by7 = b"".join(shabef_decode(out_digits[i:i+7]) for i in range(0, 91, 7))
                by13 = b"".join(shabef_decode(out_digits[i:i+13]) for i in range(0, 91, 13))
                check_bytes(by7, f"dbbi_{kname}_{op_name}_by7")
                check_bytes(by13, f"dbbi_{kname}_{op_name}_by13")

# ==============================================================================
# 5. CRUCE DE TODOS LOS CANDIDATOS MORSE CON LA RECETA COSMIC DUALITY
# ==============================================================================
print(f"\n=== 5. PROBANDO CANDIDATOS MORSE ({len(morse_candidates)}) EN LA RECETA COSMIC DUALITY ===")
T2_LIST = ["matrixsumlist", "75689787857766776109752874888", K_ROWS + K_COLS]
T3_LIST = ["lastwordsbeforearchichoice", "theone"]
T4_LIST = ["yinyang", "86", "8686", K_ROWS + K_COLS + W86_ROWS + W86_COLS]

# Filtrar los candidatos Morse mas limpios (sin '?' o alta densidad)
clean_morse = [c for c, tag in morse_candidates if 3 <= len(c) <= 30][:120]
for mc in clean_morse:
    for t2 in T2_LIST:
        for t3 in T3_LIST:
            for t4 in T4_LIST:
                test_pw(f"{mc}{t2}{t3}{t4}", "cosmic_morse_t1")
                test_pw(f"yellowblueprimes{t2}{t3}{mc}", "cosmic_morse_t4")

print(f"\nTotal candidatos unicos probados en Experimento 8: {len(tested)} | Hits AES: {hits}")

