# -*- coding: utf-8 -*-
"""
Experimento 6B:
1. Ataque B: El tablero de 14 columnas ("on a sad board but as wide as the first one seen", 28 = 2x14),
   variantes de VIC 14-wide, poema "Roses are White" + colores hex, y llaves candidatas para
   p32_trailing, salph_inner, urlblob y cosmic.
2. Pista del Usuario (Codigo Morse): Colocar cada bloque/fila/columna/espiral de la imagen Genesis (14x14)
   en linea uno seguido del otro y decodificar como Codigo Morse bajo todos los mapeos posibles:
   - Mapeo A: Blanco/Negro como '.'/'-' y Azul/Amarillo como separadores de letra Morse.
   - Mapeo B: Las 24 celdas coloreadas (15 Azules, 9 Amarillas) en linea como '.'/'-' (divididas por filas, columnas o #FEFEFE).
   - Mapeo C: Run-Length Encoding (rachas de 1s y 0s) en fila, columna, espiral Genesis y espiral Ulam.
   - Mapeo D: Morse sobre los bloques de SalPhaseIon (dbbi, faed, matrixsumlist).
"""
import base64
import hashlib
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
                if pr >= 0.72:
                    print(f"[!!! AES HIT !!!] {bname} | {label} ({mode}): {s[:60]} -> {body[:90]}")
                    hits += 1

# Reconstruir exactamente la matriz 14x14 de Genesis desde las lineas de Naddiseo (walkthrough lines 78-91)
GENESIS_LINES = [
    "00110b0010110y",
    "11b1001110b011",
    "1101110b001001",
    "0110b000011101",
    "0b1000110y0110",
    "100110y010y011",
    "100b1100010y00",
    "b11000000010y0", # Nota: fila 7 (0-based), col 4 es #FEFEFE ('f')
    "00011b0111110b",
    "11b111y0110001",
    "1101000y011011",
    "11110010b01100",
    "0b0111010y0110",
    "01b0110110b011",
]

# Verificar conteo exacto de colores en el 14x14:
flat_row_major = "".join(GENESIS_LINES)
cnt_0 = flat_row_major.count("0")
cnt_1 = flat_row_major.count("1")
cnt_b = flat_row_major.count("b")
cnt_y = flat_row_major.count("y")
print("=== 1. DUALIDAD YIN-YANG EN EL TABLERO 14x14 DE GENESIS ===")
print(f"  Blancas ('0', incluye 1 #FEFEFE): {cnt_0}")
print(f"  Negras  ('1'):                    {cnt_1}")
print(f"  Azules  ('b'):                    {cnt_b}")
print(f"  Amarillas ('y'):                  {cnt_y}")
print(f"  ¡MIRA ESO: {cnt_0} BLANCAS PURAS Y {cnt_1} NEGRAS PURAS (86 vs 86 EXACTOS)!")

# Probar "86", "8686", "8586", "8685", "159", "915", "8615986" como ingredientes yinyang / yellowblueprimes
T2 = "matrixsumlist"
T3 = "lastwordsbeforearchichoice"
for yy in ["86", "8686", "85186", "8685", "8586", "95101", "10195", "159", "915", "8615869", "8698615"]:
    test_pw(yy, "yinyang_86")
    for ybp in ["yellowblueprimes", "71791511671917233147103127", "72331471031277179151167191", "915", "159", "51923711131723"]:
        test_pw(f"{ybp}{T2}{T3}{yy}", "cosmic_86")
        test_pw(f"{ybp} {T2} {T3} {yy}", "cosmic_86_sp")

# ==============================================================================
# PARTE 2: ATAQUE B — EL TABLERO DE 14 COLUMNAS ("AS WIDE AS THE FIRST ONE SEEN")
# ==============================================================================
print("\n=== 2. ATAQUE B: TABLERO DE 14 COLUMNAS (28 = 2x14) Y P32_TRAILING / SALPH_INNER ===")
VIC28_1 = "FUBCDORA.LETHINGKYMVPS.JQZXW"
VIC28_2 = "fubcdora/lethingkymvpszjqwx."

# Si colocamos las 28 celdas de VIC28 en un tablero de 14 columnas ("as wide as the first one seen"):
# Fila 0 (14): F U B C D O R A . L E T H I
# Fila 1 (14): N G K Y M V P S . J Q Z X W
# ¿Que pasa si leemos por columnas (14 pares verticales) o aplicamos las sumas de columnas de Genesis?
for vname, v28 in [("vic1", VIC28_1), ("vic2", VIC28_2)]:
    r0, r1 = v28[:14], v28[14:]
    col_read = "".join(r0[c] + r1[c] for c in range(14))
    snake_read = r0 + r1[::-1]
    for s_cand in [v28, col_read, snake_read, col_read.replace(".", "").replace("/", "")]:
        test_pw(s_cand, f"board14_{vname}")
        test_pw(s_cand.lower(), f"board14_{vname}_low")

# Frases e instrucciones exactas alrededor de p32_trailing y salph_inner
p32_phrases = [
    "Raising the stakes without extra chances of winning. A fubcd-king & oracle-queen, thingky mvps, on a sad board but as wide as the first one seen.",
    "raisingthestakeswithoutextrachancesofwinningafubcdkingoraclequeenthingkymvpsonasadboardbutaswideasthefirstoneseen",
    "afubcdkingandoraclequeenthingkymvpsonasadboardbutaswideasthefirstoneseen",
    "fubcdkingoraclequeenthingkymvps",
    "fubcdoracletingkymvps",
    "fubcdora.lethingkymvps.jqzxw",
    "fubcdora/lethingkymvpszjqwx.",
    "incaseyoumanagetocrackthistheprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "halfandbetterhalf",
    "ciaobellao",
    "ciaobella",
    "thematrixhasyou",
    "1141",
    "14",
]
for ph in p32_phrases:
    test_pw(ph, "p32_phrase")
    test_pw(ph.lower(), "p32_phrase_low")
    test_pw(ph.upper(), "p32_phrase_up")

# ==============================================================================
# PARTE 3: PISTA DEL USUARIO — CODIGO MORSE PONIENDO CADA BLOQUE DE LA IMAGEN EN LINEA
# ==============================================================================
print("\n=== 3. PISTA DEL USUARIO: CODIGO MORSE SOBRE LOS BLOQUES DE LA IMAGEN EN LINEA ===")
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

def decode_morse_tokens(tokens):
    return "".join(MORSE_TO_CHAR.get(t, "?") for t in tokens if t)

# Generar todas las lecturas en linea de la imagen 14x14:
# 1. Fila por fila (izquierda a derecha)
line_rows = "".join(GENESIS_LINES)
# 2. Fila por fila en serpiente (boustrophedon)
line_snake = "".join(r if i % 2 == 0 else r[::-1] for i, r in enumerate(GENESIS_LINES))
# 3. Columna por columna (arriba a abajo)
line_cols = "".join("".join(GENESIS_LINES[r][c] for r in range(14)) for c in range(14))
# 4. Espiral Genesis (esquina hacia adentro)
def get_spiral_line(lines):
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
    return "".join(lines[r][c] for r, c in coords)

line_spiral_in = get_spiral_line(GENESIS_LINES)
line_spiral_out = line_spiral_in[::-1]

LINE_READINGS = [
    ("filas_LR", line_rows),
    ("filas_serpiente", line_snake),
    ("columnas_TB", line_cols),
    ("espiral_adentro", line_spiral_in),
    ("espiral_afuera", line_spiral_out),
]

# MODO MORSE A: Las celdas coloreadas ('b' y 'y') actuan como separadores entre bloques de '0' y '1',
# O los bloques de cada fila/columna separados por 'b'/'y' son letras Morse!
print("\n--- Modo Morse A: Celdas Azules/Amarillas ('b'/'y') como separadores de bloques 0/1 ---")
for rname, lstr in LINE_READINGS:
    # Reemplazar b y y por espacio separador de letras Morse
    chunks = re.split(r"[by]+", lstr)
    for zero_sym, one_sym in [(".", "-"), ("-", ".")]:
        morse_tokens = [c.replace("0", zero_sym).replace("1", one_sym) for c in chunks if c]
        decoded = decode_morse_tokens(morse_tokens)
        valid_cnt = sum(ch != "?" for ch in decoded)
        print(f"  [{rname:16s} | 0={zero_sym} 1={one_sym}] ({valid_cnt}/{len(decoded)} validos): {decoded}")
        test_pw(decoded, f"morseA_{rname}_{zero_sym}")
        test_pw(decoded.lower(), f"morseA_low_{rname}_{zero_sym}")
        test_pw(decoded.replace("?", ""), f"morseA_clean_{rname}_{zero_sym}")
        test_pw(decoded.replace("?", "").lower(), f"morseA_clean_low_{rname}_{zero_sym}")

# MODO MORSE B: Solo las 24 celdas coloreadas ('b'=15, 'y'=9) puestas en linea una seguida de otra,
# usando como separador de letra las filas/columnas que NO tienen o SI tienen color, o agrupadas por filas!
print("\n--- Modo Morse B: Las 24 celdas coloreadas (Azul/Amarillo) por fila y por columna ---")
for mode_name, grid_iter in [
    ("por_filas", ["".join(ch for ch in GENESIS_LINES[r] if ch in "by") for r in range(14)]),
    ("por_columnas", ["".join(GENESIS_LINES[r][c] for r in range(14) if GENESIS_LINES[r][c] in "by") for c in range(14)]),
]:
    for b_sym, y_sym in [(".", "-"), ("-", ".")]:
        toks = [seg.replace("b", b_sym).replace("y", y_sym) for seg in grid_iter if seg]
        dec = decode_morse_tokens(toks)
        print(f"  [Colores {mode_name:12s} | b={b_sym} y={y_sym}] tokens={toks} -> '{dec}'")
        test_pw(dec, f"morseB_{mode_name}_{b_sym}")
        test_pw(dec.lower(), f"morseB_low_{mode_name}_{b_sym}")
        for t4 in ["yinyang", "86", "95101", ""]:
            test_pw(f"{dec.lower()}{T2}{T3}{t4}", "morseB_cosmic")

# Tambien la tira continua de los 24 colores en cada lectura (filas, columnas, espiral),
# dividida en grupos fijos de 2, 3, 4 elementos Morse
for rname, lstr in LINE_READINGS:
    only_by = "".join(ch for ch in lstr if ch in "by")
    for b_sym, y_sym in [(".", "-"), ("-", ".")]:
        m_str = only_by.replace("b", b_sym).replace("y", y_sym)
        for grp in (2, 3, 4):
            toks = [m_str[i:i+grp] for i in range(0, 24, grp)]
            dec = decode_morse_tokens(toks)
            if "?" not in dec:
                print(f"  [24 colores {rname:15s} | b={b_sym} | grp={grp}] -> '{dec}'")
                test_pw(dec, f"morseB24_{rname}_{b_sym}_{grp}")
                test_pw(dec.lower(), f"morseB24_low_{rname}_{b_sym}_{grp}")

# MODO MORSE C: Run-Length Encoding (rachas consecutivas de 1s y 0s en cada fila/linea)
# Si una racha corta (longitud 1) = '.' y una racha larga (longitud >=2) = '-', separado por filas o por color!
print("\n--- Modo Morse C: Run-Length (racha corta=1 -> '.', racha larga>=2 -> '-') por fila y columna ---")
for dir_name, lines14 in [
    ("filas", [r.replace("b", "1").replace("y", "0") for r in GENESIS_LINES]),
    ("columnas", ["".join(GENESIS_LINES[r][c] for r in range(14)).replace("b", "1").replace("y", "0") for c in range(14)]),
]:
    # En cada fila de 14 bits, las rachas de '1's forman un caracter Morse!
    morse_ones = []
    morse_zeros = []
    for ln in lines14:
        runs1 = [ "." if len(m) == 1 else "-" for m in re.findall(r"1+", ln) ]
        runs0 = [ "." if len(m) == 1 else "-" for m in re.findall(r"0+", ln) ]
        morse_ones.append("".join(runs1))
        morse_zeros.append("".join(runs0))
    dec1 = decode_morse_tokens(morse_ones)
    dec0 = decode_morse_tokens(morse_zeros)
    print(f"  [Rachas de 1s por {dir_name:8s}] {morse_ones} -> '{dec1}'")
    print(f"  [Rachas de 0s por {dir_name:8s}] {morse_zeros} -> '{dec0}'")
    for d in (dec1, dec0):
        test_pw(d, f"morseC_{dir_name}")
        test_pw(d.lower(), f"morseC_low_{dir_name}")
        test_pw(d.replace("?", "").lower(), f"morseC_clean_{dir_name}")

# MODO MORSE D: Codigo Morse en DBBI (91) y FAED (570)
# ¿Y si en DBBI las 3 letras 'a' (o los primos {b,c,e,g} vs compuestos {a,d,f,h,i}) son '.', '-' y espacio Morse?
print("\n--- Modo Morse D: DBBI con 'a' / 'd' / 'i' como separadores de letra y primos/compuestos como '.'/'-' ---")
for sep_ch in ['a', 'd', 'i', 'c', 'h', 'f', 'g']:
    chunks_d = DBBI.split(sep_ch)
    for p_sym, c_sym in [(".", "-"), ("-", ".")]:
        toks = []
        for ch_blk in chunks_d:
            t = "".join(p_sym if c in "bceg" else c_sym for c in ch_blk)
            if t:
                toks.append(t)
        dec = decode_morse_tokens(toks)
        valid_ratio = sum(x != "?" for x in dec) / max(1, len(dec))
        if valid_ratio >= 0.70:
            print(f"  [DBBI sep='{sep_ch}' | prime={p_sym}] ({valid_ratio:.0%} validos) -> '{dec}'")
            test_pw(dec, f"morseD_dbbi_{sep_ch}_{p_sym}")
            test_pw(dec.lower(), f"morseD_dbbi_low_{sep_ch}_{p_sym}")
            test_pw(dec.replace("?", "").lower(), f"morseD_dbbi_clean_{sep_ch}_{p_sym}")

print(f"\nTotal candidatos AES probados en Experimento 6B: {len(tested)} | Hits AES: {hits}")

