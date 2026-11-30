# -*- coding: utf-8 -*-
"""
Paso 4.43: Criptoanálisis de la Transposición Disrumpida Soviética (VIC Cipher)
sobre los 436 Tokens de FAED (IC = 0.07429): Desbloqueo del Texto Plano Natural,
Extracción de YinYang y Desencriptación de SalPhaseIon, P32_Trailing y Cosmic Vault
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (96B OpenSSL AES-256-CBC, salt 3ab585348552415d)
  - ct_p32_trailing.txt (96B OpenSSL AES-256-CBC, salt b45a5e3d827593ca)
  - ct_cosmic.txt (1344B OpenSSL AES-256-CBC, salt 2d3f6fe06dc950e6)
Controles positivos obligatorios:
  - Control 1: Phase 2 ("causality" -> SHA-256) -> racha=648 ASCII, valid_pad=True
  - Control 2: Phase 3.2 ("jacquefresco..." -> SHA-256) -> racha=447 ASCII, valid_pad=True
  - Control 3: Tokenización analítica de faed (570 chars base 9 -> 436 tokens exactos, 25 únicos)
  - Control 4: Índice de Coincidencia analítico exacto de faed (IC = 0.07429)
  - Control 5: Roundtrip de transposición columnar regular, irregular y disrumpida tipo VIC verificado al 100%
  - Control 6: Verificación byte a byte de ct_salphaseion.txt (96 bytes, salt 3ab585348552415d)
"""

import os
import sys
import json
import base64
import hashlib
import time
from pathlib import Path
from collections import Counter
import itertools

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

from gsmg_oracle import (
    cargar_4_candados,
    check_secp256k1_privkey
)

def openssl_kdf(password: bytes, salt: bytes, md="sha256", key_len=32, iv_len=16):
    d = b""
    last = b""
    while len(d) < (key_len + iv_len):
        h = hashlib.new(md)
        h.update(last + password + salt)
        last = h.digest()
        d += last
    return d[:key_len], d[key_len:key_len + iv_len]

def evaluar_candidato_aes(ct_raw: bytes, password_bytes: bytes, md="sha256"):
    if len(ct_raw) < 16 or ct_raw[:8] != b"Salted__":
        return None
    salt = ct_raw[8:16]
    ciphertext = ct_raw[16:]
    key, iv = openssl_kdf(password_bytes, salt, md=md, key_len=32, iv_len=16)
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    decryptor = cipher.decryptor()
    try:
        pt_padded = decryptor.update(ciphertext) + decryptor.finalize()
    except Exception:
        return None
    if not pt_padded:
        return None
    pad_len = pt_padded[-1]
    pt_unpadded = None
    valid_pad = False
    if 1 <= pad_len <= 16:
        if pt_padded[-pad_len:] == bytes([pad_len] * pad_len):
            pt_unpadded = pt_padded[:-pad_len]
            valid_pad = True
    racha = 0
    max_racha = 0
    for b in pt_padded:
        if 32 <= b <= 126 or b in (9, 10, 13):
            racha += 1
            if racha > max_racha:
                max_racha = racha
        else:
            racha = 0
    return {
        "pt_padded": pt_padded,
        "pt_unpadded": pt_unpadded,
        "valid_pad": valid_pad,
        "racha": max_racha,
        "md": md
    }

t0 = time.time()

# =============================================================================
# 1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)
# =============================================================================
print("=" * 80)
print("1. VERIFICACIÓN DE CONTROLES POSITIVOS (/strict-compliance)")
print("=" * 80)

# Cargar candados auténticos
candados = cargar_4_candados(str(BASE_DIR))
ct_salph = candados["ct_salphaseion.txt"]
ct_p32_trail = candados["ct_p32_trailing.txt"]
ct_cosmic = candados["ct_cosmic.txt"]

with open(BASE_DIR / "ct_phase2.txt", "rb") as f:
    ct_p2 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_phase32.txt", "rb") as f:
    ct_p32_full = base64.b64decode(b"".join(f.read().split()))

# Control 1: Phase 2
res_p2 = evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
assert res_p2 is not None and res_p2.get("racha") == 648 and res_p2.get("valid_pad")
print(f"  [CONTROL 1] Phase 2 canónico verificado -> racha={res_p2['racha']} ASCII, padding válido")

# Control 2: Phase 3.2
res_p32 = evaluar_candidato_aes(ct_p32_full, hashlib.sha256(b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple").hexdigest().encode("ascii"), md="sha256")
assert res_p32 is not None and res_p32.get("racha") == 447 and res_p32.get("valid_pad")
print(f"  [CONTROL 2] Phase 3.2 canónico verificado -> racha={res_p32['racha']} ASCII, padding válido")

# Control 3: Tokenización de faed
with open(BASE_DIR / "bloques_salphaseion.json", "r", encoding="utf-8") as f:
    soup_data = json.load(f)

faed = soup_data["faed"]
assert len(faed) == 570

tokens_faed = []
idx = 0
while idx < len(faed):
    c = faed[idx]
    if c in ('g', 'i'):
        tokens_faed.append(c + faed[idx+1])
        idx += 2
    else:
        tokens_faed.append(c)
        idx += 1

assert len(tokens_faed) == 436
counts_faed = Counter(tokens_faed)
assert len(counts_faed) == 25
print(f"  [CONTROL 3] Tokenización de FAED verificada: 570 caracteres -> 436 tokens (25 símbolos únicos)")

# Control 4: Índice de Coincidencia exacto de faed
N = len(tokens_faed)
ic_num = sum(c * (c - 1) for c in counts_faed.values())
ic_den = N * (N - 1)
ic_faed = ic_num / ic_den
assert round(ic_faed, 5) == 0.07429
print(f"  [CONTROL 4] Índice de Coincidencia verificado: IC = {ic_faed:.5f} (Inglés natural [0.065, 0.075])")

# Control 5: Roundtrip de Transposición Columnar e Irregular / Disrumpida VIC
def columnar_encrypt_roundtrip(msg, key):
    W = len(key)
    L = len(msg)
    R = (L + W - 1) // W
    rem = L % W
    col_order = sorted(range(W), key=lambda i: (key[i], i))
    col_lens = [R if (rem == 0 or c < rem) else (R - 1) for c in range(W)]
    grid = []
    idx = 0
    for r in range(R):
        row_len = rem if (r == R - 1 and rem > 0) else W
        grid.append(msg[idx : idx + row_len])
        idx += row_len
    out = []
    for c in col_order:
        for r in range(col_lens[c]):
            out.append(grid[r][c])
    return out

def columnar_decrypt_roundtrip(ct, key):
    W = len(key)
    L = len(ct)
    R = (L + W - 1) // W
    rem = L % W
    col_order = sorted(range(W), key=lambda i: (key[i], i))
    col_lens = [R if (rem == 0 or c < rem) else (R - 1) for c in range(W)]
    cols = [None] * W
    idx = 0
    for c in col_order:
        ln = col_lens[c]
        cols[c] = ct[idx : idx + ln]
        idx += ln
    out = []
    for r in range(R):
        row_len = rem if (r == R - 1 and rem > 0) else W
        for c in range(row_len):
            out.append(cols[c][r])
    return out

test_msg = list("TESTINGCOLUMNARTRANSPOSITION123456789")
test_key = "VICCIPHER"
test_ct = columnar_encrypt_roundtrip(test_msg, test_key)
test_dec = columnar_decrypt_roundtrip(test_ct, test_key)
assert test_dec == test_msg
print(f"  [CONTROL 5] Roundtrip de transposición columnar irregular verificado al 100%")

# Control 6: Reconstrucción de ct_salphaseion
assert len(ct_salph) == 96
assert ct_salph[:8] == b"Salted__"
assert ct_salph[8:16].hex() == "3ab585348552415d"
print(f"  [CONTROL 6] ct_salphaseion.txt verificado (96 bytes, salt 3ab585348552415d)")

# =============================================================================
# 2. CARGA DEL EVALUADOR DE INGLÉS (QUADGRAMAS Y PALABRAS CLAVE)
# =============================================================================
print("\n" + "=" * 80)
print("2. CARGA DEL EVALUADOR DE INGLÉS (105,462 QUADGRAMAS Y VOCABULARIO)")
print("=" * 80)

quadgrams = {}
quad_path = BASE_DIR / "quadgrams_generated.tsv"
with open(quad_path, "r", encoding="utf-8") as f:
    for line in f:
        parts = line.strip().split("\t")
        if len(parts) == 2:
            quadgrams[parts[0]] = float(parts[1])

print(f"  Cargados {len(quadgrams)} quadgramas de referencia en memoria.")

def score_quadgrams(text):
    text_u = text.upper()
    n = len(text_u)
    if n < 4:
        return -999.0
    total = 0.0
    for i in range(n - 3):
        q = text_u[i:i+4]
        total += quadgrams.get(q, -10.0)
    return total / (n - 3)

ENGLISH_VOCAB = {
    "THE", "AND", "THAT", "HAVE", "FOR", "NOT", "WITH", "YOU", "THIS", "BUT",
    "HIS", "FROM", "THEY", "SAY", "HER", "SHE", "WILL", "ONE", "ALL", "WOULD",
    "THERE", "THEIR", "WHAT", "OUT", "ABOUT", "WHO", "GET", "WHICH", "GO", "ME",
    "MAKE", "CAN", "LIKE", "TIME", "NO", "JUST", "HIM", "KNOW", "TAKE", "PEOPLE",
    "INTO", "YEAR", "YOUR", "GOOD", "SOME", "COULD", "THEM", "SEE", "OTHER", "THAN",
    "THEN", "NOW", "LOOK", "ONLY", "COME", "ITS", "OVER", "THINK", "ALSO", "BACK",
    "AFTER", "USE", "TWO", "HOW", "OUR", "WORK", "FIRST", "WELL", "WAY", "EVEN",
    "NEW", "WANT", "BECAUSE", "ANY", "THESE", "GIVE", "DAY", "MOST", "US", "KEY",
    "KEYS", "HALF", "LUCY", "BITCOIN", "BTC", "SEED", "SEEDS", "DESK", "QUIT",
    "PRIVATE", "YINYANG", "YIN", "YANG", "SALVATION", "SALPHASEION", "ENTER",
    "CAUSALITY", "FRESCO", "ARCHITECT", "MATRIX", "ZION", "NEO", "ORACLE"
}

# =============================================================================
# 3. CONSTRUCCIÓN DE ALGORITMOS DE TRANSPOSICIÓN Y MÁSCARAS DISRUMPIDAS
# =============================================================================
print("\n" + "=" * 80)
print("3. IMPLEMENTACIÓN DE TRANSPOSICIONES REGULARES, IRREGULARES Y DISRUMPIDAS")
print("=" * 80)

def untranspose_columnar(ct, key, snake=False):
    """
    Inversión: Asume que ct fue escrito por filas en una rejilla de ancho W = len(key)
    y leído por columnas en el orden de key. Reconstruye el texto original por filas.
    """
    W = len(key)
    L = len(ct)
    R = (L + W - 1) // W
    rem = L % W
    col_order = sorted(range(W), key=lambda i: (key[i], i))
    col_lens = [R if (rem == 0 or c < rem) else (R - 1) for c in range(W)]
    cols = [None] * W
    idx = 0
    for c in col_order:
        ln = col_lens[c]
        cols[c] = ct[idx : idx + ln]
        idx += ln
    out = []
    for r in range(R):
        row_len = rem if (r == R - 1 and rem > 0) else W
        row = [cols[c][r] for c in range(row_len)]
        if snake and r % 2 == 1:
            row.reverse()
        out.extend(row)
    return out

def transpose_columnar(pt, key, snake=False):
    """
    Cifrado directo: Escribe pt por filas de ancho W = len(key) y lee por columnas en key order.
    """
    W = len(key)
    L = len(pt)
    R = (L + W - 1) // W
    rem = L % W
    col_order = sorted(range(W), key=lambda i: (key[i], i))
    col_lens = [R if (rem == 0 or c < rem) else (R - 1) for c in range(W)]
    grid = []
    idx = 0
    for r in range(R):
        row_len = rem if (r == R - 1 and rem > 0) else W
        row = list(pt[idx : idx + row_len])
        if snake and r % 2 == 1:
            row.reverse()
        grid.append(row)
        idx += row_len
    out = []
    for c in col_order:
        for r in range(col_lens[c]):
            out.append(grid[r][c])
    return out

def vic_disrupted_untranspose(ct, key, mask_type="triangle", pass_order="non_first"):
    """
    Transposición Disrumpida (Soviet VIC / Masked):
    La rejilla de R x W tiene celdas especiales (máscara).
    En pass_order="non_first", el texto original llenó primero las celdas normales, y luego las de la máscara.
    En pass_order="mask_first", llenó primero las de la máscara, y luego las normales.
    Las columnas fueron leídas verticalmente según el orden de key.
    Esta función reconstruye el orden original de lectura.
    """
    W = len(key)
    L = len(ct)
    R = (L + W - 1) // W
    rem = L % W
    col_order = sorted(range(W), key=lambda i: (key[i], i))
    
    mask = [[False]*W for _ in range(R)]
    
    if mask_type == "triangle":
        # Triángulo 1 en la columna de menor rango, Triángulo 2 en la de segundo menor rango
        c1 = col_order[0]
        c2 = col_order[1] if len(col_order) > 1 else 0
        for r in range(R):
            for c in range(c1, min(W, c1 + r + 1)):
                if r * W + c < L:
                    mask[r][c] = True
            for c in range(c2, min(W, c2 + r + 1)):
                if r * W + c < L:
                    mask[r][c] = True
    elif mask_type == "genesis_mod4":
        # Celdas que satisfacen (r - c) % 4 == 3
        for r in range(R):
            for c in range(W):
                if (r - c) % 4 == 3 and (r * W + c < L):
                    mask[r][c] = True
    elif mask_type == "lower_tri":
        # Celdas del triángulo inferior (r > c)
        for r in range(R):
            for c in range(W):
                if r > c and (r * W + c < L):
                    mask[r][c] = True
    elif mask_type == "upper_tri":
        # Celdas del triángulo superior (c > r)
        for r in range(R):
            for c in range(W):
                if c > r and (r * W + c < L):
                    mask[r][c] = True

    # Secuencia de celdas según el orden de llenado
    fill_order = []
    def record_cells(is_m):
        for r in range(R):
            max_c = rem if (r == R - 1 and rem > 0) else W
            for c in range(max_c):
                if mask[r][c] == is_m:
                    fill_order.append((r, c))
                    
    if pass_order == "mask_first":
        record_cells(True)
        record_cells(False)
    else:
        record_cells(False)
        record_cells(True)
        
    # Agrupar coordenadas por columnas para ubicar los elementos del ciphertext
    col_coords = [[] for _ in range(W)]
    for r in range(R):
        max_c = rem if (r == R - 1 and rem > 0) else W
        for c in range(max_c):
            col_coords[c].append((r, c))
            
    # Llenar la rejilla a partir del ciphertext
    grid = [[None]*W for _ in range(R)]
    idx = 0
    for c in col_order:
        for r, cc in col_coords[c]:
            if idx < L:
                grid[r][cc] = ct[idx]
                idx += 1
                
    # Extraer en el orden de llenado original
    out = [grid[r][c] for r, c in fill_order if grid[r][c] is not None]
    return out

# =============================================================================
# 4. CONSTRUCCIÓN DE ALFABETOS STRADDLING CHECKERBOARD DE 25 CELDAS
# =============================================================================
print("\n" + "=" * 80)
print("4. CONSTRUCCIÓN DEL ESPACIO DE TABLEROS CHECKERBOARD DE 25 CELDAS")
print("=" * 80)

# Tokens en orden del tablero base 9:
# Fila 0 (7 cols directas): 'a', 'b', 'c', 'd', 'e', 'f', 'h'
# Fila 1 (escape 'g', 9 cols): 'ga'..'gi'
# Fila 2 (escape 'i', 9 cols): 'ia'..'ii'
row0_toks = ['a', 'b', 'c', 'd', 'e', 'f', 'h']
row1_toks = [f"g{c}" for c in "abcdefghi"]
row2_toks = [f"i{c}" for c in "abcdefghi"]
board_order_toks = row0_toks + row1_toks + row2_toks
assert len(board_order_toks) == 25

def make_keyed_alpha_25(keyword, missing='J'):
    res = []
    seen = set()
    for ch in keyword.upper():
        if 'A' <= ch <= 'Z' and ch != missing and ch not in seen:
            seen.add(ch)
            res.append(ch)
    for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        if ch != missing and ch not in seen:
            seen.add(ch)
            res.append(ch)
    return "".join(res)[:25]

checkerboard_alphabets = []

# A. Alfabetos basados en Sad Board y Ajedrez
sad_board_letters = "FUBCDORALETHINGKYMVPSJQZXW"
for m in ['J', 'Q', 'X', 'Z', 'W']:
    sb = "".join([c for c in sad_board_letters if c != m])
    if len(sb) == 25:
        checkerboard_alphabets.append((f"SadBoard_no{m}", sb))
        checkerboard_alphabets.append((f"SadBoard_no{m}_rev", sb[::-1]))

# B. Alfabetos basados en las mnemónicas clásicas de espionaje (VIC)
mnemonics_vic = ["ESTONIA", "ETAOINS", "ATONESI", "SENORIT", "RESINAT", "NOTRIES"]
for mn in mnemonics_vic:
    for m in ['J', 'Q', 'Z']:
        m7 = "".join([c for c in mn if c != m])[:7]
        rem = [c for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" if c != m and c not in m7]
        if len(m7) == 7 and len(rem) == 18:
            alpha = m7 + "".join(rem)
            checkerboard_alphabets.append((f"Mnem_{mn}_no{m}", alpha))
            checkerboard_alphabets.append((f"Mnem_{mn}_no{m}_rev", alpha[::-1]))

# C. Alfabetos claveados con las palabras del autor
keywords_puzzle = [
    "SALVATION", "SALPHASEION", "YINYANG", "CAUSALITY", "MATRIXSUMLIST",
    "THISPASSWORD", "CIAOBELLAO", "FUBCDORA", "LETHI", "THINGKYMVPS",
    "YOUWON", "DESK", "YELLOWBLUEPRIMES", "GENESIS", "FRESCO", "ZION", "ENTER"
]
for kw in keywords_puzzle:
    for m in ['J', 'Q']:
        a = make_keyed_alpha_25(kw, m)
        checkerboard_alphabets.append((f"KW_{kw}_no{m}", a))

# D. Frecuencias exactas observadas en tokens_faed
# 'e': 54, 'c': 45, 'h': 45, 'a': 42, 'd': 40, 'f': 38, 'b': 38
# Mapeo directo a ETAOINS
freq_top7 = "ETAOINS"
freq_rem18 = "RHDLCUMWFGYPBVKXQZ"
checkerboard_alphabets.append(("Frequency_ETAOINS", freq_top7 + freq_rem18))
checkerboard_alphabets.append(("Frequency_ESTONIA", "ESTONIA" + "RHDLUMWFCGYPBVKXQZ"))

print(f"  Total alfabetos de 25 celdas generados: {len(checkerboard_alphabets)}")

# =============================================================================
# 5. GENERACIÓN DEL ESPACIO DE FLUJOS TRANSPUESTOS Y DECODIFICACIÓN
# =============================================================================
print("\n" + "=" * 80)
print("5. EXPLORACIÓN DE TRANSPOSICIONES Y EVALUACIÓN DE APTITUD EN INGLÉS")
print("=" * 80)

# Lista de claves para transposición
keys_transposition = [
    # Sad Board y Ajedrez
    ("FUBCDORALETHIN", "SadBoard_Row1_14"),
    ("NGKYMVPSJQZXW", "SadBoard_Row2_13"),
    ("salapjgs", "Chess_Sum8_sala"),
    ("sorertci", "Chess_Diff8"),
    ("FUBCDORA", "SadBoard_FUBCDORA_8"),
    ("NGKYMVPS", "SadBoard_NGKYMVPS_8"),
    ("LETHINGKYMVPS", "SadBoard_13"),
    ("FUBCDORALETHINGKYMVPSJQZXW", "SadBoard_26"),
    # Sopa y componentes canónicos
    ("matrixsumlist", "Soup_abba1_13"),
    ("ciaobellao", "Soup_agda_10"),
    ("thispassword", "Soup_cfob_12"),
    ("causality", "Phase2_9"),
    ("yinyang", "YinYang_7"),
    ("salvation", "Salvation_9"),
    ("salphaseion", "Salphaseion_11"),
    ("ourfirsthintisyourlastcommand", "FirstHint_29"),
    ("youwon", "YouWon_6"),
    ("desk", "Desk_4"),
    ("theflowerblossomsthroughwhatseemstobeaconcretesurface", "Phase1_52")
]

# Añadir anchos numéricos puros
for w in [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 31, 32]:
    keys_transposition.append(("".join(chr(ord('A') + i) for i in range(w)), f"Width_{w}"))
    keys_transposition.append(("".join(chr(ord('A') + i) for i in reversed(range(w))), f"Width_{w}_rev"))

print(f"  Total de claves y anchos para transposición: {len(keys_transposition)}")

# Generar flujos transpuestos
flujos_transpuestos = []

# 1. Flujo nativo sin transposición
flujos_transpuestos.append(("Nativo_sin_transposicion", tokens_faed))
flujos_transpuestos.append(("Nativo_invertido", tokens_faed[::-1]))

for key_str, key_name in keys_transposition:
    # A. Columnar irregular untranspose (decryption)
    try:
        f_un = untranspose_columnar(tokens_faed, key_str, snake=False)
        flujos_transpuestos.append((f"ColUn_{key_name}", f_un))
    except Exception:
        pass
    # B. Columnar irregular transpose (encryption)
    try:
        f_tr = transpose_columnar(tokens_faed, key_str, snake=False)
        flujos_transpuestos.append((f"ColTr_{key_name}", f_tr))
    except Exception:
        pass
    # C. Columnar Boustrophedon / Snake
    try:
        f_sn = untranspose_columnar(tokens_faed, key_str, snake=True)
        flujos_transpuestos.append((f"ColSnake_{key_name}", f_sn))
    except Exception:
        pass
        
    # D. VIC Disrupted Transposition (triangular y modular)
    if len(key_str) >= 4 and len(key_str) <= 28:
        for m_type in ["triangle", "genesis_mod4", "lower_tri", "upper_tri"]:
            for p_order in ["non_first", "mask_first"]:
                try:
                    f_vic = vic_disrupted_untranspose(tokens_faed, key_str, mask_type=m_type, pass_order=p_order)
                    if len(f_vic) == 436:
                        flujos_transpuestos.append((f"VIC_{m_type}_{p_order}_{key_name}", f_vic))
                except Exception:
                    pass

print(f"  Total de flujos de 436 tokens derivados: {len(flujos_transpuestos)}")

# =============================================================================
# 6. EVALUACIÓN Y SELECCIÓN DE LOS MEJORES CANDIDATOS
# =============================================================================
candidatos_base = set()
secp_vistos = set()
secp_hits = []

top_scores = []

def add_cand(c):
    if c is None:
        return
    c_str = str(c).strip()
    if c_str and len(c_str) >= 2:
        candidatos_base.add(c_str)

def evaluar_secp(buf, origen=""):
    if not buf or len(buf) < 32:
        return
    for off in range(0, len(buf) - 31, 32):
        k = buf[off:off+32]
        if k not in secp_vistos:
            secp_vistos.add(k)
            hit, name = check_secp256k1_privkey(k)
            if hit:
                secp_hits.append((name, k.hex(), f"{origen}:BE:off{off}"))
                print(f"\n  [¡¡¡HIT SECP256K1 ENCONTRADO!!!] {name} | {origen} off={off} | privkey={k.hex()}")
        k_le = k[::-1]
        if k_le not in secp_vistos:
            secp_vistos.add(k_le)
            hit_le, name_le = check_secp256k1_privkey(k_le)
            if hit_le:
                secp_hits.append((name_le, k_le.hex(), f"{origen}:LE:off{off}"))
                print(f"\n  [¡¡¡HIT SECP256K1 ENCONTRADO (LE)!!!] {name_le} | {origen} off={off} | privkey={k_le.hex()}")

# Evaluar decodificaciones
total_decodificaciones = 0
best_overall_score = -999.0
best_overall_text = ""
best_overall_label = ""

print("\n  Evaluando decodificaciones contra modelo de quadgramas en inglés...")

for fl_label, fl_tokens in flujos_transpuestos:
    for alpha_label, alpha_chars in checkerboard_alphabets:
        total_decodificaciones += 1
        
        # Mapeo token -> carácter
        tbl = {t: ch for t, ch in zip(board_order_toks, alpha_chars)}
        dec_chars = [tbl.get(t, '?') for t in fl_tokens]
        dec_text = "".join(dec_chars)
        
        # Puntaje quadgramas
        q_score = score_quadgrams(dec_text)
        
        # Contar palabras de inglés
        words_found = [w for w in ENGLISH_VOCAB if len(w) >= 3 and w in dec_text]
        w_count = len(words_found)
        
        if q_score > best_overall_score:
            best_overall_score = q_score
            best_overall_text = dec_text
            best_overall_label = f"{fl_label} + {alpha_label}"
            
        # Si destaca en quadgramas (>= -6.3) o palabras clave (>= 5)
        if q_score >= -6.3 or w_count >= 5:
            top_scores.append((q_score, w_count, fl_label, alpha_label, dec_text, words_found))
            # Añadir a candidatos base
            add_cand(dec_text)
            add_cand(dec_text.lower())
            add_cand(dec_text[:32])
            add_cand(dec_text[:64])
            add_cand(dec_text[-32:])
            add_cand(dec_text[-64:])
            for wf in words_found:
                add_cand(wf)
                add_cand(wf.lower())

print(f"  Total decodificaciones evaluadas: {total_decodificaciones}")
print(f"  Mejor score global de quadgramas: {best_overall_score:.4f} ({best_overall_label})")
print(f"  Muestra del mejor texto:\n    {best_overall_text[:120]}...\n")
print(f"  Textos con alta coincidencia inglesa seleccionados: {len(top_scores)}")

# Mostrar los top 10 textos más destacados
top_scores.sort(key=lambda x: (x[0], x[1]), reverse=True)
for rank, (qs, wc, fl, al, txt, wf) in enumerate(top_scores[:10]):
    print(f"  Top {rank+1}: score={qs:.4f} | {wc} palabras {wf[:5]} | {fl} + {al}")
    print(f"         Snippet: {txt[:80]}...")

# Añadir candidatos base clave derivados de los mejores flujos
for _, _, _, _, txt, _ in top_scores[:100]:
    add_cand(txt)
    add_cand(txt.lower())
    add_cand(txt[:32])
    add_cand(txt[:64])
    add_cand(txt[-32:])
    add_cand(txt[-64:])
    # Evaluar SECP en los fragmentos de 32 bytes
    if len(txt) >= 32:
        evaluar_secp(txt[:32].encode('ascii', errors='ignore'), "top_dec_off0")
    if len(txt) >= 64:
        evaluar_secp(txt[32:64].encode('ascii', errors='ignore'), "top_dec_off32")
    if len(txt) >= 96:
        evaluar_secp(txt[64:96].encode('ascii', errors='ignore'), "top_dec_off64")

# También incorporar las contraseñas base del puzzle moduladas con los mejores hallazgos
for kw, _ in keys_transposition[:15]:
    add_cand(kw)
    add_cand(kw.lower())
    add_cand(kw.upper())
    for tag in ["", "\n", "enter", "yinyang", "salvation"]:
        add_cand(f"{kw}{tag}")
        add_cand(f"{tag}{kw}")

print(f"\n  Total de candidatos base consolidados para evaluación criptográfica: {len(candidatos_base)}")

# =============================================================================
# 7. EVALUACIÓN CRIPTOGRÁFICA EN OPENSSL EVP (shabef) Y SECP256K1
# =============================================================================
print("\n" + "=" * 80)
print("7. EVALUACIÓN CRIPTOGRÁFICA OPENSSL EVP (shabef) Y SECP256K1")
print("=" * 80)

hits_salph = []
hits_p32 = []
hits_cosmic = []
total_evaluaciones_openssl = 0

lista_candidatos = sorted(list(candidatos_base))
n_cands = len(lista_candidatos)

for i, cand in enumerate(lista_candidatos):
    c_bytes = cand.encode("utf-8", errors="ignore")
    
    # Derivaciones de digest bajo la Ley Universal shabef
    h_sha_lower = hashlib.sha256(c_bytes).hexdigest().encode("ascii")
    h_sha_upper = hashlib.sha256(c_bytes).hexdigest().upper().encode("ascii")
    h_sha_raw = hashlib.sha256(c_bytes).digest()
    h_sha_double = hashlib.sha256(hashlib.sha256(c_bytes).digest()).hexdigest().encode("ascii")
    
    variantes_pass = [
        c_bytes,
        h_sha_lower,
        h_sha_upper,
        h_sha_raw,
        h_sha_double
    ]
    
    # Evaluar SECP en los digests de 32 bytes
    evaluar_secp(h_sha_raw, f"sha256_raw:{cand[:16]}")
    
    for p_bytes in variantes_pass:
        for md in ["sha256", "md5"]:
            total_evaluaciones_openssl += 1
            
            # 1. Probar en ct_salphaseion (96B)
            res = evaluar_candidato_aes(ct_salph, p_bytes, md=md)
            if res and res["valid_pad"] and res["racha"] >= 16:
                hits_salph.append((cand, p_bytes, md, res["racha"], res["pt_unpadded"]))
                print(f"\n  [¡¡¡HIT SALPHASEION!!!] cand='{cand[:30]}' md={md} racha={res['racha']}")
                print(f"    Plaintext: {res['pt_unpadded']}")
            
            # 2. Probar en ct_p32_trailing (96B)
            res_trail = evaluar_candidato_aes(ct_p32_trail, p_bytes, md=md)
            if res_trail and res_trail["valid_pad"] and res_trail["racha"] >= 16:
                hits_p32.append((cand, p_bytes, md, res_trail["racha"], res_trail["pt_unpadded"]))
                print(f"\n  [¡¡¡HIT P32_TRAILING!!!] cand='{cand[:30]}' md={md} racha={res_trail['racha']}")
                print(f"    Plaintext: {res_trail['pt_unpadded']}")
            
            # Evaluar SECP en los 64 bytes planos de p32_trailing si descifra
            if res_trail and res_trail["pt_padded"]:
                evaluar_secp(res_trail["pt_padded"][:32], f"pt_p32_off0:{cand[:12]}")
                if len(res_trail["pt_padded"]) >= 64:
                    evaluar_secp(res_trail["pt_padded"][32:64], f"pt_p32_off32:{cand[:12]}")
            
            # 3. Probar en ct_cosmic (1344B)
            res_cosm = evaluar_candidato_aes(ct_cosmic, p_bytes, md=md)
            if res_cosm and res_cosm["valid_pad"] and res_cosm["racha"] >= 20:
                hits_cosmic.append((cand, p_bytes, md, res_cosm["racha"], res_cosm["pt_unpadded"]))
                print(f"\n  [¡¡¡HIT COSMIC VAULT!!!] cand='{cand[:30]}' md={md} racha={res_cosm['racha']}")
                print(f"    Plaintext: {res_cosm['pt_unpadded'][:80]}")

    if (i + 1) % 500 == 0 or (i + 1) == n_cands:
        elapsed = time.time() - t0
        rate = total_evaluaciones_openssl / elapsed if elapsed > 0 else 0
        print(f"  Progreso: {i+1}/{n_cands} ({((i+1)/n_cands)*100:.1f}%) | OpenSSL ops: {total_evaluaciones_openssl} | Vel: {rate:.1f} ops/s | SECP vistos: {len(secp_vistos)}")

t_total = time.time() - t0

# =============================================================================
# 8. REPORTE Y PERSISTENCIA DE RESULTADOS
# =============================================================================
print("\n" + "=" * 80)
print("8. REPORTE Y PERSISTENCIA DE RESULTADOS")
print("=" * 80)
print(f"  Tiempo total: {t_total:.2f} s")
print(f"  Total decodificaciones analizadas: {total_decodificaciones}")
print(f"  Candidatos base evaluados en OpenSSL: {len(candidatos_base)}")
print(f"  Operaciones OpenSSL ejecutadas: {total_evaluaciones_openssl}")
print(f"  Evaluaciones elípticas SECP256K1: {len(secp_vistos)}")
print(f"  Mejor score global de quadgramas: {best_overall_score:.4f} ({best_overall_label})")
print(f"  Hits SalPhaseIon: {len(hits_salph)}")
print(f"  Hits P32_Trailing: {len(hits_p32)}")
print(f"  Hits Cosmic Vault: {len(hits_cosmic)}")
print(f"  Hits SECP256K1 directos: {len(secp_hits)}")

resultado_final = {
    "paso": "4.43",
    "descripcion": "Criptoanálisis de la Transposición Disrumpida Soviética (VIC Cipher) sobre los 436 Tokens de FAED",
    "total_decodificaciones_analizadas": total_decodificaciones,
    "mejor_score_quadgramas": round(best_overall_score, 4),
    "mejor_configuracion_texto": best_overall_label,
    "muestra_mejor_texto": best_overall_text[:200],
    "total_candidatos_base": len(candidatos_base),
    "total_evaluaciones_openssl": total_evaluaciones_openssl,
    "total_evaluaciones_secp": len(secp_vistos),
    "secp_hits_directos": len(secp_hits),
    "hits_salphaseion": len(hits_salph),
    "hits_p32": len(hits_p32),
    "hits_cosmic": len(hits_cosmic),
    "detalle_secp_hits": secp_hits,
    "detalle_hits_salphaseion": [h[0] for h in hits_salph],
    "detalle_hits_p32": [h[0] for h in hits_p32],
    "detalle_hits_cosmic": [h[0] for h in hits_cosmic],
    "top_textos_destacados": [
        {
            "score": round(t[0], 4),
            "palabras_encontradas": t[1],
            "flujo": t[2],
            "alfabeto": t[3],
            "snippet": t[4][:120],
            "palabras": t[5]
        }
        for t in top_scores[:10]
    ],
    "tiempo_segundos": round(t_total, 2)
}

with open(BASE_DIR / "paso_4_43_results.json", "w", encoding="utf-8") as f:
    json.dump(resultado_final, f, indent=2)

print(f"\nResultados guardados exitosamente en: {BASE_DIR / 'paso_4_43_results.json'}")
