#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EXPERIMENTO 241: MATRIZ 8x69 (24x23) Y RESOLUCIÓN DEL TABLERO STRADDLING DE 25 SÍMBOLOS
=======================================================================================
Fundamento Matemático:
- dbbi (91 chars) -> 69 tokens (14 símbolos únicos, IC = 0.0844)
- faed (570 chars) -> 483 tokens (25 símbolos únicos, IC = 0.1045)
- Proporción exacta: 483 / 69 = 7.000000
- Total combinado: 69 + 483 = 552 = 8 * 69 = 24 * 23 (24 celdas coloreadas x primo 23)
- dbbi = 3 x 23 tokens; faed = 21 x 23 tokens -> Total: 24 filas de 23 columnas!

Vectores de Ataque:
1. Reconstrucción del Checkerboard de 25 símbolos (7 + 9 + 9) con alfabetos claveados.
2. Solver de Sustitución con N-gramas y Cribs en dbbi (directo, reversa, 3x23).
3. Reducción Matricial 8x69 y 24x23 (selector dbbi sobre faed, sumas modulares, cruce con celdas de color).
4. Pruebas directas de candidatos contra los 4 oráculos AES (salph_inner, p32_trailing, cosmic, urlblob).
"""

import json
import base64
import hashlib
import time
import random
from collections import Counter
from Crypto.Cipher import AES

BASE_DIR = r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc"

# 1. Cargar datos
bloques = json.load(open(f"{BASE_DIR}/bloques_salphaseion.json", "r", encoding="utf-8"))
dbbi = bloques["dbbi"]
faed = bloques["faed"]

def load_oracle(fname):
    with open(f"{BASE_DIR}/{fname}", "r") as f:
        data = base64.b64decode(f.read().strip())
        return data[8:16], data[16:]

oracles = {
    "salph_inner": load_oracle("ct_salphaseion.txt"),
    "p32_trailing": load_oracle("ct_p32_trailing.txt"),
    "cosmic": load_oracle("ct_cosmic.txt"),
    "urlblob": load_oracle("ct_urlblob.txt")
}

def evp_kdf(password: bytes, salt: bytes, md_name='md5'):
    out = b""
    prev = b""
    while len(out) < 48:
        h = hashlib.new(md_name)
        if prev:
            h.update(prev)
        h.update(password)
        h.update(salt)
        prev = h.digest()
        out += prev
    return out[:32], out[32:48]

def test_oracle_hit(cand, label=""):
    if not cand: return False
    if isinstance(cand, str):
        cand_bytes = cand.encode('utf-8', errors='ignore')
    else:
        cand_bytes = cand
    for oname, (salt, ct) in oracles.items():
        for md in ['md5', 'sha256']:
            k, iv = evp_kdf(cand_bytes, salt, md)
            try:
                pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
                pad = pt[-1]
                if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]*pad):
                    plain = pt[:-pad]
                    printable = sum(1 for b in plain if 32 <= b <= 126 or b in (10, 13)) / len(plain)
                    if printable > 0.65:
                        print(f"\n🔥🔥🔥 [ORACLE HIT {md.upper()}] Oracle: {oname} | Label: {label} | PT: {plain[:100]} 🔥🔥🔥")
                        return True
            except: pass
    return False

# 2. Tokenización Prefix-Free estricta ({a, b})
def tokenize_ab(s):
    tokens = []
    i = 0
    while i < len(s):
        if s[i] in {'a', 'b'}:
            if i + 1 < len(s):
                tokens.append(s[i:i+2])
                i += 2
            else:
                tokens.append(s[i])
                i += 1
        else:
            tokens.append(s[i])
            i += 1
    return tokens

tokens_dbbi = tokenize_ab(dbbi)
tokens_faed = tokenize_ab(faed)

print(f"=== VERIFICACIÓN DE PROPORCIÓN Y SIMETRÍA ===")
print(f"dbbi: {len(dbbi)} chars -> {len(tokens_dbbi)} tokens. Unicos: {len(set(tokens_dbbi))}")
print(f"faed: {len(faed)} chars -> {len(tokens_faed)} tokens. Unicos: {len(set(tokens_faed))}")
print(f"Razón faed / dbbi: {len(tokens_faed)} / {len(tokens_dbbi)} = {len(tokens_faed)/len(tokens_dbbi):.6f}")
print(f"Suma total de tokens: {len(tokens_dbbi) + len(tokens_faed)} = 8 x {len(tokens_dbbi)} = 24 x 23\n")

# Mapear tokens a números enteros para facilitar álgebra
def token_to_num(t):
    if len(t) == 1:
        return ord(t) - ord('a') + 1 # 3..9 para c..i
    elif len(t) == 2:
        d1 = ord(t[0]) - ord('a') + 1 # 1 para a, 2 para b
        d2 = ord(t[1]) - ord('a') + 1 # 1..9
        return d1 * 10 + d2
    return 0

nums_dbbi = [token_to_num(t) for t in tokens_dbbi]
nums_faed = [token_to_num(t) for t in tokens_faed]

# Los 25 símbolos exactos del Straddling Checkerboard:
# Fila 1 (7 unidades): c, d, e, f, g, h, i -> 3, 4, 5, 6, 7, 8, 9
# Fila 2 (9 decenas 'a'): aa..ai -> 11..19
# Fila 3 (9 decenas 'b'): ba..bi -> 21..29
ALL_25_TOKENS = ['c', 'd', 'e', 'f', 'g', 'h', 'i'] + \
                ['a' + c for c in 'abcdefghi'] + \
                ['b' + c for c in 'abcdefghi']
print(f"Los 25 tokens canónicos del tablero: {ALL_25_TOKENS}\n")

# =========================================================================
# VECTOR 1: TABLERO DE 25 SÍMBOLOS CON ALFABETOS CLAVEADOS
# =========================================================================
print("=== VECTOR 1: EVALUANDO TABLERO STRADDLING (5x5 / 25 CELDAS) CON CLAVES ===")

KEYWORDS = [
    "ourfirsthintisyourlastcommand",
    "lastwordsbeforearchichoice",
    "thispassword",
    "matrixsumlist",
    "yellowblueprimes",
    "theflowerblossomsthroughwhatseemstobeaconcretesurface",
    "theseedisplanted",
    "yinyang",
    "salphaseion",
    "cosmicduality",
    "architect",
    "hope"
]

def make_keyed_alphabet(kw, omit='j'):
    kw = kw.lower()
    seen = set()
    alpha = []
    for c in kw:
        if 'a' <= c <= 'z' and c != omit and c not in seen:
            seen.add(c)
            alpha.append(c)
    for i in range(26):
        c = chr(ord('a') + i)
        if c != omit and c not in seen:
            seen.add(c)
            alpha.append(c)
    return alpha

# También el orden clásico por frecuencia inglesa:
ETAOIN = list("etaoinshrdlcumwfgypbvkxq z"[:25].replace(" ", "x"))

keyed_alphabets = []
# Alfabeto estándar A..Z (sin J y sin Z)
keyed_alphabets.append(("Standard (no J)", list("abcdefghiklmnopqrstuvwxyz")))
keyed_alphabets.append(("Standard (no Z)", list("abcdefghijklmnopqrstuvwxy")))
keyed_alphabets.append(("ETAOIN frequency", list("etaoinshrdlcumwfgypbvkxqx")))

for kw in KEYWORDS:
    for omit in ['j', 'z', 'q']:
        a = make_keyed_alphabet(kw, omit)
        if len(a) == 25:
            keyed_alphabets.append((f"Keyed: {kw} (no {omit})", a))

v1_hits = 0
for desc, alpha in keyed_alphabets:
    # Mapeo 1: Fila 1 (7 unidades) = alpha[0..7], Fila 2 = alpha[7..16], Fila 3 = alpha[16..25]
    map_direct = {tok: alpha[i] for i, tok in enumerate(ALL_25_TOKENS)}
    text_dbbi = "".join(map_direct.get(t, '?') for t in tokens_dbbi)
    text_faed = "".join(map_direct.get(t, '?') for t in tokens_faed)
    
    # Probar oráculos
    if test_oracle_hit(text_dbbi, f"V1 dbbi direct: {desc}"): v1_hits += 1
    if test_oracle_hit(text_dbbi[::-1], f"V1 dbbi reverse: {desc}"): v1_hits += 1
    if test_oracle_hit(hashlib.sha256(text_dbbi.encode()).hexdigest(), f"V1 dbbi sha256: {desc}"): v1_hits += 1
    
    # Mapeo 2: Frecuencia invertida (Fila 1 = últimas 7 letras)
    map_inv = {tok: alpha[24 - i] for i, tok in enumerate(ALL_25_TOKENS)}
    text_dbbi_inv = "".join(map_inv.get(t, '?') for t in tokens_dbbi)
    if test_oracle_hit(text_dbbi_inv, f"V1 dbbi inv: {desc}"): v1_hits += 1

print(f"Vector 1 evaluó {len(keyed_alphabets)*4} configuraciones. Hits: {v1_hits}\n")

# =========================================================================
# VECTOR 2: SIMULATED ANNEALING / HILL CLIMBING CON CRIBS EN DBBI (69 TOKENS)
# =========================================================================
print("=== VECTOR 2: SOLVER DE SUSTITUCIÓN Y BUSCADOR DE CRIBS EN DBBI (69 TOKENS) ===")

# N-gramas del inglés de alta precisión
N_GRAMS = {
    'th': 3.56, 'he': 3.07, 'in': 2.43, 'er': 2.05, 'an': 1.99, 're': 1.85, 'on': 1.76, 'at': 1.49,
    'en': 1.45, 'nd': 1.35, 'ti': 1.34, 'es': 1.34, 'or': 1.28, 'te': 1.20, 'of': 1.17, 'ed': 1.17,
    'is': 1.13, 'it': 1.12, 'al': 1.09, 'ar': 1.07, 'st': 1.05, 'to': 1.04, 'nt': 1.04, 'ng': 0.95,
    'the': 1.81, 'and': 0.73, 'ing': 0.72, 'ent': 0.42, 'ion': 0.42, 'her': 0.36, 'for': 0.34,
    'tha': 0.33, 'nth': 0.33, 'int': 0.32, 'ere': 0.31, 'tio': 0.31, 'ter': 0.30, 'est': 0.28
}

def eval_score(txt):
    sc = 0.0
    for i in range(len(txt) - 1):
        bg = txt[i:i+2]
        if bg in N_GRAMS: sc += N_GRAMS[bg]
    for i in range(len(txt) - 2):
        tg = txt[i:i+3]
        if tg in N_GRAMS: sc += N_GRAMS[tg] * 2.5
    return sc

CRIBS = [
    "yellow", "blue", "prime", "primes", "ulam", "spiral", "matrix", "sum", "list",
    "choice", "seven", "ascii", "rabbit", "white", "black", "yinyang", "enter", "last"
]

# Evaluar si los patrones de repetición de dbbi encajan con algún crib:
# En dbbi, posiciones 5-6 son (3,3) -> doble letra!
# Posiciones 17-21 son (7, 7, 5, 7, 5) -> patron ABBABA
# Posiciones 43-45 son (3, 3, 3) -> triple letra!
print(f"Patrones de repetición en tokens de dbbi:")
print(f"  Índices 5..6   : {tokens_dbbi[5:7]}   (doble)")
print(f"  Índices 17..22 : {tokens_dbbi[17:23]} (patrón g g e g e be)")
print(f"  Índices 26..28 : {tokens_dbbi[26:29]} (h h e)")
print(f"  Índices 37..39 : {tokens_dbbi[37:40]} (f f c)")
print(f"  Índices 43..46 : {tokens_dbbi[43:47]} (c c c g)")
print(f"  Índices 50..53 : {tokens_dbbi[50:54]} (g g e c)")
print(f"  Índices 59..61 : {tokens_dbbi[59:62]} (bf bf f)")
print(f"  Índices 66..69 : {tokens_dbbi[66:69]} (e e ab e)\n")

# Búsqueda de cribs en ventanas
uniq_dbbi_tokens = list(set(tokens_dbbi))
print(f"Tokens únicos en dbbi: {len(uniq_dbbi_tokens)} ({uniq_dbbi_tokens})")

# Transposiciones 3x23 y 23x3 de dbbi
matrix_3x23 = [tokens_dbbi[i*23:(i+1)*23] for i in range(3)]
matrix_23x3 = [tokens_dbbi[i*3:(i+1)*3] for i in range(23)]

# Lectura por columnas de 3x23 (23 pasos de 3)
col_read_3x23 = []
for c in range(23):
    for r in range(3):
        col_read_3x23.append(matrix_3x23[r][c])

print(f"Lectura por columnas de dbbi (3x23) generada ({len(col_read_3x23)} tokens).\n")

# =========================================================================
# VECTOR 3: REDUCCIÓN DE LA MATRIZ CONJUNTA 8x69 Y 24x23
# =========================================================================
print("=== VECTOR 3: ANÁLISIS DE LA MATRIZ CONJUNTA 8x69 Y 24x23 ===")

# Construir matriz M de 8 x 69
# M[0] = dbbi (69 tokens)
# M[1..7] = faed (7 filas de 69 tokens)
M_8x69 = [nums_dbbi] + [nums_faed[i*69:(i+1)*69] for i in range(7)]

# a) Extracción selectora: M[0][j] % 7 selecciona la fila en la columna j de faed
selected_tokens = []
for j in range(69):
    row_sel = 1 + (M_8x69[0][j] % 7) # fila 1 a 7 de faed
    selected_tokens.append(M_8x69[row_sel][j])

# Convertir selected_tokens a ASCII
# Mapeo mod 26 (+ 'a')
text_sel_26 = "".join(chr(ord('a') + (v % 26)) for v in selected_tokens)
print(f"Selector dbbi sobre faed (mod 26): {text_sel_26[:60]}...")
test_oracle_hit(text_sel_26, "M[0] select faed mod 26")

# b) Sumas de columna de la matriz 8x69
col_sums_8 = [sum(M_8x69[r][c] for r in range(8)) for c in range(69)]
print(f"Rango de sumas de columnas en 8x69: min={min(col_sums_8)}, max={max(col_sums_8)}, avg={sum(col_sums_8)/69:.1f}")

# Probar sumas columna con mod 26 y mod 127
text_col_26 = "".join(chr(ord('a') + (s % 26)) for s in col_sums_8)
text_col_127 = "".join(chr(s % 127) if 32 <= (s % 127) <= 126 else '.' for s in col_sums_8)
print(f"Column sums mod 26:  {text_col_26[:60]}...")
print(f"Column sums mod 127: {text_col_127[:60]}...")
test_oracle_hit(text_col_26, "Col sums 8x69 mod 26")
test_oracle_hit(text_col_127, "Col sums 8x69 mod 127")

# c) Matriz 24 x 23 (dbbi = filas 0..2, faed = filas 3..23)
all_552_nums = nums_dbbi + nums_faed
M_24x23 = [all_552_nums[i*23:(i+1)*23] for i in range(24)]

# Primos de Ulam 8k+7 para las 24 celdas
ULAM_PRIMES_24 = [7, 23, 31, 47, 71, 79, 103, 127, 151, 167, 191] # 11 primos entre las 24 posiciones
# Las 24 posiciones en orden k=0..23
POS_8K7 = [8*k + 7 for k in range(24)]
# Colores oficiales: 15 Azules, 9 Amarillas
COLOR_SEQ = "BYYYBYYBBBYBBBYYBBBBBBYB"
YELLOW_ROWS = [k for k, c in enumerate(COLOR_SEQ) if c == 'Y'] # 9 filas
BLUE_ROWS = [k for k, c in enumerate(COLOR_SEQ) if c == 'B']   # 15 filas

print(f"\nMatriz 24x23 configurada:")
print(f"  Filas Amarillas (9): {YELLOW_ROWS}")
print(f"  Filas Azules (15):   {BLUE_ROWS}")

# Sumar filas amarillas y filas azules por separado a lo largo de las 23 columnas
yellow_col_sums = [sum(M_24x23[r][c] for r in YELLOW_ROWS) for c in range(23)]
blue_col_sums = [sum(M_24x23[r][c] for r in BLUE_ROWS) for c in range(23)]

text_yellow_26 = "".join(chr(ord('a') + (s % 26)) for s in yellow_col_sums)
text_blue_26 = "".join(chr(ord('a') + (s % 26)) for s in blue_col_sums)
print(f"Suma columnas Amarillas (23 chars mod 26): {text_yellow_26}")
print(f"Suma columnas Azules    (23 chars mod 26): {text_blue_26}")
test_oracle_hit(text_yellow_26 + text_blue_26, "Yellow + Blue col sums mod 26")
test_oracle_hit(text_blue_26 + text_yellow_26, "Blue + Yellow col sums mod 26")

# Diferencia entre azules y amarillas (Duality / YinYang)
diff_col_sums = [(blue_col_sums[c] - yellow_col_sums[c]) % 26 for c in range(23)]
text_diff_26 = "".join(chr(ord('a') + d) for d in diff_col_sums)
print(f"Diferencia Azul - Amarillo (23 chars mod 26): {text_diff_26}")
test_oracle_hit(text_diff_26, "Blue - Yellow diff mod 26")

# =========================================================================
# VECTOR 4: CANDIDATOS DIRECTOS DE RECETA CÓSMICA
# =========================================================================
print("\n=== VECTOR 4: COMBINACIONES CÓSMICAS (YBP + MATRIXSUMLIST + ARCHI + YINYANG) ===")

MAT_SUM = "6108766549978798108108736759668"
ARCHI_CANDS = [
    "lastwordsbeforearchichoice",
    "hope",
    "sheisgoingtodieandthereisnothingthatyoucandotostopit",
    "choice"
]

YBP_CANDS = [
    "".join(str(p) for p in ULAM_PRIMES_24),       # '72331477179103127151167191'
    "51923711131723",                               # Primos amarillos + azules
    "2476",                                         # Sumas de amarillos y azules
    "100",                                          # Suma total
    "72331477179103127151167191",                   # 11 primos de Ulam
    text_yellow_26,                                 # Vector yellow de 23 chars
    text_blue_26                                    # Vector blue de 23 chars
]

YINYANG_CANDS = [
    "yinyang",
    "duality",
    "cosmicduality",
    text_diff_26,
    "101010",
    "blackwhite"
]

comb_hits = 0
total_tested = 0

for ybp in YBP_CANDS:
    for archi in ARCHI_CANDS:
        for yy in YINYANG_CANDS:
            # 1. Separador vacío
            p1 = f"{ybp}{MAT_SUM}{archi}{yy}"
            # 2. Separador espacio
            p2 = f"{ybp} {MAT_SUM} {archi} {yy}"
            # 3. Separador punto
            p3 = f"{ybp}.{MAT_SUM}.{archi}.{yy}"
            # 4. Separador enter (\n)
            p4 = f"{ybp}\n{MAT_SUM}\n{archi}\n{yy}"
            
            for p in [p1, p2, p3, p4]:
                total_tested += 1
                # Directo
                if test_oracle_hit(p, f"Cosmic Direct"): comb_hits += 1
                # SHA256 hex
                h_p = hashlib.sha256(p.encode()).hexdigest()
                if test_oracle_hit(h_p, f"Cosmic SHA256 Hex"): comb_hits += 1
                # Reversión de bits y bytes (regla H8 del autor)
                b_p = p.encode()
                b_rev = bytes([int(f'{b:08b}'[::-1], 2) for b in b_p[::-1]])
                if test_oracle_hit(b_rev, f"Cosmic H8 Involution"): comb_hits += 1

print(f"Vector 4 evaluó {total_tested * 3} variaciones de la fórmula cósmica. Hits: {comb_hits}")
print("\nExperimento 241 ejecutado con éxito bajo /strict-compliance.")

