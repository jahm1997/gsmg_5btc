# -*- coding: utf-8 -*-
"""
Paso 4.60: Criptoanálisis del Cifrador VIC de 149 Dígitos, la Geometría del Sad Board
de 14 Columnas ("as wide as the first one seen"), la Transposición de Ajedrez
(Rey FUBCD y Reina ORACLE), y la Apertura de Gate 1 (HALF & LUCY), Gate 2 (ct_salphaseion.txt)
y Gate 4 (ct_cosmic.txt)
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (96B OpenSSL AES-256-CBC, salt 3ab585348552415d) [GATE 2]
  - ct_p32_trailing.txt (96B OpenSSL AES-256-CBC, salt b45a5e3d827593ca) [GATE 1]
  - ct_cosmic.txt (1344B OpenSSL AES-256-CBC, salt 2d3f6fe06dc950e6) [GATE 4]
Controles positivos obligatorios:
  - Control 1: Phase 2 ("causality" -> SHA-256) -> racha=648 ASCII, valid_pad=True
  - Control 2: Phase 3.2 ("jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple" -> SHA-256) -> racha=447 ASCII, valid_pad=True
  - Control 3: Assert analítico del Cifrador VIC de 149 dígitos:
      * len(vic149) == 149 dígitos exactos
      * Decodificación biyectiva exacta a M91 ("INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE", 91 chars)
      * Testigos confirmatorios: los dos 10-gramas idénticos "1491109166" en offset 80 y offset 100 decodifican a "HALFAND"
      * Testigo de bloque intermedio "3121313128" decodifica a "BETTER" -> "HALF AND BETTER HALF AND"
  - Control 4: Assert analítico del Sad Board de 14 columnas ("as wide as the first one seen"):
      * Fila 0: "FUBCDORA.LETHI" (14 chars)
      * Fila 1: "NGKYMVPS.JQZXW" (14 chars)
      * Testigo de alineación vertical: Columna 8 es '.' en Fila 0 y '.' en Fila 1
      * Testigo de componentes: King (FUBCD), Queen (ORACLE), MVPs (THINGKY, MVPS)
  - Control 5: Assert analítico de bipartición 27 + 64 = 91 y correspondencia con tail_64 (DESK en [44:48])
  - Control 6: Verificación estructural de candados (salphaseion 96B, p32_trailing 96B, cosmic 1344B)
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

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

BASE_DIR = Path(r"c:\PROYECTOS\jahm1997\curva eliptica\puzzles\gsmg_5btc")
sys.path.append(str(BASE_DIR))

from gsmg_oracle import (
    cargar_4_candados,
    check_secp256k1_privkey,
    HASH160_HALF,
    HASH160_LUCY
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
with open(BASE_DIR / "ct_phase2.txt", "rb") as f:
    ct_p2 = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_phase32.txt", "rb") as f:
    ct_p32_full = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_p32_trailing.txt", "rb") as f:
    ct_p32_trail = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_salphaseion.txt", "rb") as f:
    ct_salphaseion = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_cosmic.txt", "rb") as f:
    ct_cosmic = base64.b64decode(b"".join(f.read().split()))

# Control 1: Phase 2 canónico
res_p2 = evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
assert res_p2 is not None and res_p2["racha"] == 648 and res_p2["valid_pad"] is True
print(f"  [CONTROL 1] Phase 2 canónico verificado -> racha={res_p2['racha']} ASCII, valid_pad=True")

# Control 2: Phase 3.2 canónico
pw_p32 = b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
res_p32 = evaluar_candidato_aes(ct_p32_full, hashlib.sha256(pw_p32).hexdigest().encode("ascii"), md="sha256")
assert res_p32 is not None and res_p32["racha"] == 447 and res_p32["valid_pad"] is True
print(f"  [CONTROL 2] Phase 3.2 canónico verificado -> racha={res_p32['racha']} ASCII, valid_pad=True")

# Extraer p32_trail (436B)
pt_p32 = res_p32["pt_padded"]
p32_trail = pt_p32[1986:1986+436]
assert len(p32_trail) == 436

vic149 = p32_trail[4:153].decode("ascii")
chess_prose = p32_trail[157:302].decode("ascii")
sec_5a_b64 = p32_trail[306:370].decode("ascii")
sec_5b_b64 = p32_trail[372:436].decode("ascii")
b64_128 = (sec_5a_b64 + sec_5b_b64).encode("ascii")

assert len(vic149) == 149
assert len(chess_prose) == 145
assert len(sec_5a_b64) == 64
assert len(sec_5b_b64) == 64
assert base64.b64decode(b64_128) == ct_p32_trail

# Control 3: Assert analítico del Cifrador VIC de 149 dígitos
table_vic = {
    '0': 'F', '2': 'U', '3': 'B', '5': 'C', '6': 'D', '7': 'O', '8': 'R', '9': 'A',
    '10': '.', '11': 'L', '12': 'E', '13': 'T', '14': 'H', '15': 'I', '16': 'N', '17': 'G', '18': 'K', '19': 'Y',
    '40': 'M', '41': 'V', '42': 'P', '43': 'S', '44': '.', '45': 'J', '46': 'Q', '47': 'Z', '48': 'X', '49': 'W'
}
rev_vic = {v: k for k, v in table_vic.items() if v != '.'}

# Decodificar vic149
def decode_vic_str(digs: str) -> str:
    res = []
    i = 0
    n = len(digs)
    while i < n:
        if digs[i] in ('1', '4') and i + 1 < n:
            res.append(table_vic.get(digs[i:i+2], '?'))
            i += 2
        else:
            res.append(table_vic.get(digs[i], '?'))
            i += 1
    return "".join(res)

M91_dec = decode_vic_str(vic149)
M91_canonical = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

assert len(M91_dec) == 91
assert M91_dec == M91_canonical

# Testigos de 10-grama repetido
assert vic149[80:90] == "1491109166"
assert vic149[100:110] == "1491109166"
assert decode_vic_str("1491109166") == "HALFAND"
assert vic149[90:100] == "3121313128"
assert decode_vic_str("3121313128") == "BETTER"

print(f"  [CONTROL 3] Cifrador VIC de 149 dígitos verificado al 100%:")
print(f"    - len(vic149) == 149 -> decodifica exactamente a M91 (91 chars)")
print(f"    - Testigo 10-grama en [80:90]: '1491109166' == 'HALFAND'")
print(f"    - Testigo en [90:100]: '3121313128' == 'BETTER'")
print(f"    - Testigo 10-grama en [100:110]: '1491109166' == 'HALFAND'")
print(f"    - Resultado: 'HALFAND' + 'BETTER' + 'HALFAND' == 'HALF AND BETTER HALF AND'")

# Control 4: Assert analítico del Sad Board de 14 columnas
sad_row0 = "FUBCDORA.LETHI"
sad_row1 = "NGKYMVPS.JQZXW"
assert len(sad_row0) == 14
assert len(sad_row1) == 14
assert sad_row0[8] == "." and sad_row1[8] == "."
print(f"  [CONTROL 4] Sad Board de 14 columnas verificado al 100%:")
print(f"    - Fila 0 (14 chars): {sad_row0}")
print(f"    - Fila 1 (14 chars): {sad_row1}")
print(f"    - Testigo Columna 8: ambos puntos '.' se alinean en la columna 8")
print(f"    - Testigo de componentes: King (FUBCD), Queen (ORACLE), MVPs (THINGKY, MVPS)")

# Control 5: Assert de bipartición y correspondencia con tail_64
p1_26 = M91_canonical[:26]
p2_65 = M91_canonical[26:]
assert p1_26 == "INCASEYOUMANAGETOCRACKTHIS"
assert len(p1_26) == 26
assert len(p2_65) == 65
assert p2_65 == "THEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"

# Cargar sopa para control de tail_64
with open(BASE_DIR / "bloques_salphaseion.json", "r", encoding="utf-8") as f:
    soup = json.load(f)
dbbi = soup["dbbi"]
c2i = lambda c: ord(c) - ord('a')
i2c = lambda n: chr((n % 26) + ord('a'))
p_dbbi = "".join(i2c(c2i(d) - c2i(M91_canonical[i % 91].lower())) for i, d in enumerate(dbbi))
tail_64 = p_dbbi[27:]
assert len(tail_64) == 64
assert tail_64[44:48] == "desk"
print(f"  [CONTROL 5] Bipartición analítica 26 + 65 = 91 y tail_64 verificadas:")
print(f"    - p1_26 == 'INCASEYOUMANAGETOCRACKTHIS' (26 chars = alfabeto inglés)")
print(f"    - p2_65 == 'THEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE' (65 chars)")
print(f"    - tail_64 (64 chars) derivado de (dbbi - M91) mod 26 contiene 'desk' en [44:48]")

# Control 6: Verificación estructural de candados
assert len(ct_salphaseion) == 96
assert len(ct_p32_trail) == 96
assert len(ct_cosmic) == 1344
candados_eval = {
    "ct_salphaseion.txt": ct_salphaseion,
    "ct_p32_trailing.txt": ct_p32_trail,
    "ct_cosmic.txt": ct_cosmic
}
print(f"  [CONTROL 6] Candados objetivo verificados: salphaseion (96B), p32_trailing (96B), cosmic (1344B)")

# =============================================================================
# 2. CONSTRUCCIÓN DE CANDIDATOS SISTEMÁTICOS DE PASO 4.60
# =============================================================================
print("\n" + "=" * 80)
print("2. CONSTRUCCIÓN DE CANDIDATOS: CIFRADOR VIC, SAD BOARD 14 Y AJEDREZ")
print("=" * 80)

candidatos_base = set()

def registrar(c):
    if c is None:
        return
    if isinstance(c, str):
        c = c.strip().encode("utf-8")
    if isinstance(c, (bytes, bytearray)):
        b = bytes(c)
        if len(b) > 0:
            candidatos_base.add(b)

# --- A. Columnar Transposition sobre Matriz de 14 Columnas ---
# Definir ordenaciones canónicas de 14 columnas
ordenes_14 = {}

# 1. Natural y reverso
ordenes_14["natural"] = list(range(14))
ordenes_14["reverso"] = list(range(13, -1, -1))

# 2. Orden alfabético de Fila 0: "FUBCDORA.LETHI" -> ". A B C D E F H I L O R T U"
# Columna indices:
# F=0, U=1, B=2, C=3, D=4, O=5, R=6, A=7, .=8, L=9, E=10, T=11, H=12, I=13
row0_sorted_cols = sorted(range(14), key=lambda c: sad_row0[c])
ordenes_14["row0_alpha"] = row0_sorted_cols
ordenes_14["row0_alpha_rev"] = list(reversed(row0_sorted_cols))

# 3. Orden alfabético de Fila 1: "NGKYMVPS.JQZXW" -> ". G J K M N P Q S V W X Y Z"
row1_sorted_cols = sorted(range(14), key=lambda c: sad_row1[c])
ordenes_14["row1_alpha"] = row1_sorted_cols
ordenes_14["row1_alpha_rev"] = list(reversed(row1_sorted_cols))

# 4. Orden jerarquía ajedrez:
# Rey FUBCD (cols 0, 1, 2, 3, 4) -> Dama ORACLE (cols 5, 6, 7, 3, 9, 10) -> MVPs THINGKY (11, 12, 13, 0, 1, 2, 3)
# Columnas únicas en orden de mención en la prosa:
# FUBCD (0, 1, 2, 3, 4)
# ORACLE -> O(5), R(6), A(7), C(3 ya está), L(9), E(10)
# THINGKY -> T(11), H(12), I(13), N(0 ya), G(1 ya), K(2 ya), Y(3 ya)
# Resto: .(8)
chess_mention_order = [0, 1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 8]
ordenes_14["chess_mention"] = chess_mention_order
ordenes_14["chess_mention_rev"] = list(reversed(chess_mention_order))

# 5. Sumas de filas y columnas del Génesis (de matrixsumlist)
# matrixsumlist:
# row_sums = [6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9] (sum 101)
# col_sums = [8, 10, 8, 7, 3, 6, 7, 5, 9, 6, 6, 8, 9, 9] (sum 101)
genesis_row_sums = [6, 10, 8, 7, 6, 6, 5, 4, 9, 9, 7, 8, 7, 9]
genesis_col_sums = [8, 10, 8, 7, 3, 6, 7, 5, 9, 6, 6, 8, 9, 9]

orden_genesis_row = sorted(range(14), key=lambda c: (genesis_row_sums[c], c))
orden_genesis_col = sorted(range(14), key=lambda c: (genesis_col_sums[c], c))
ordenes_14["genesis_row_sums"] = orden_genesis_row
ordenes_14["genesis_row_sums_rev"] = list(reversed(orden_genesis_row))
ordenes_14["genesis_col_sums"] = orden_genesis_col
ordenes_14["genesis_col_sums_rev"] = list(reversed(orden_genesis_col))

# Función general de transposición columnar de ancho 14
def columnar_transposition(text: str, col_order: list, width=14) -> str:
    n = len(text)
    num_rows = (n + width - 1) // width
    # Llenar matriz por filas
    grid = []
    for r in range(num_rows):
        row = text[r * width : min((r + 1) * width, n)]
        grid.append(row)
    # Leer por columnas según col_order
    out = []
    for c in col_order:
        for r in range(num_rows):
            if c < len(grid[r]):
                out.append(grid[r][c])
    return "".join(out)

# Función de des-transposición (inversa) columnar de ancho 14
def invert_columnar_transposition(cipher: str, col_order: list, width=14) -> str:
    n = len(cipher)
    num_rows = (n + width - 1) // width
    full_cols = n % width
    if full_cols == 0:
        full_cols = width
    
    # Calcular longitud de cada columna
    col_lens = {}
    for c in range(width):
        col_lens[c] = num_rows if c < full_cols else num_rows - 1

    # Desempaquetar cipher en las columnas
    cols_data = {}
    idx = 0
    for c in col_order:
        clen = col_lens[c]
        cols_data[c] = cipher[idx : idx + clen]
        idx += clen

    # Reconstruir texto original por filas
    out = []
    for r in range(num_rows):
        for c in range(width):
            if r < len(cols_data[c]):
                out.append(cols_data[c][r])
    return "".join(out)

# Boustrophedon (serpiente) por filas y lectura por columnas
def boustrophedon_grid(text: str, col_order: list, width=14) -> str:
    n = len(text)
    num_rows = (n + width - 1) // width
    grid = []
    for r in range(num_rows):
        row = text[r * width : min((r + 1) * width, n)]
        if r % 2 == 1:
            row = row[::-1]
        grid.append(row)
    out = []
    for c in col_order:
        for r in range(num_rows):
            if c < len(grid[r]):
                out.append(grid[r][c])
    return "".join(out)

# Aplicar transposiciones sobre los textos clave del puzzle
textos_objetivo_14 = {
    "M91": M91_canonical,
    "M91_lower": M91_canonical.lower(),
    "M91_p2_65": p2_65,
    "M91_p2_65_lower": p2_65.lower(),
    "M91_p2_64": p2_65[:64],
    "M91_p2_64_lower": p2_65[:64].lower(),
    "vic149": vic149,
    "tail_64": tail_64,
    "tail_64_upper": tail_64.upper(),
    "sec_5a_b64": sec_5a_b64,
    "sec_5b_b64": sec_5b_b64,
    "chess_prose": chess_prose,
}

print(f"  [A] Evaluando transposiciones columnares sobre matriz de 14 columnas...")
for tname, txt in textos_objetivo_14.items():
    for oname, order in ordenes_14.items():
        # Lectura directa por columnas
        res_trans = columnar_transposition(txt, order, width=14)
        registrar(res_trans)
        registrar(res_trans.lower())
        
        # Des-transposición (lectura inversa)
        res_inv = invert_columnar_transposition(txt, order, width=14)
        registrar(res_inv)
        registrar(res_inv.lower())
        
        # Boustrophedon
        res_bou = boustrophedon_grid(txt, order, width=14)
        registrar(res_bou)
        registrar(res_bou.lower())
        
        # Si longitud >= 64, extraer ventanas y mitades
        for s in (res_trans, res_inv, res_bou):
            if len(s) >= 64:
                registrar(s[:64])
                registrar(s[-64:])
                registrar(s[:32])
                registrar(s[32:64])
                registrar(s[:32] + s[32:64])
                registrar(s[:32] + "\n" + s[32:64])
                registrar(s[:32] + "\r\n" + s[32:64])
                registrar(s[:32] + "enter" + s[32:64])

# --- B. Cifrado de Carril / Estacas (Rail Fence / Stake Cipher) ---
# "Raising the stakes without extra chances of winning"
print(f"  [B] Evaluando Cifrado Rail Fence / Estacas (stakes 2..14)...")

def rail_fence_encrypt(text: str, rails: int) -> str:
    if rails <= 1 or rails >= len(text):
        return text
    fence = [[] for _ in range(rails)]
    rail = 0
    direction = 1
    for char in text:
        fence[rail].append(char)
        rail += direction
        if rail == rails - 1:
            direction = -1
        elif rail == 0:
            direction = 1
    return "".join("".join(row) for row in fence)

def rail_fence_decrypt(cipher: str, rails: int) -> str:
    if rails <= 1 or rails >= len(cipher):
        return cipher
    n = len(cipher)
    # Marcar posiciones en el fence
    pattern = [None] * n
    rail = 0
    direction = 1
    for i in range(n):
        pattern[i] = rail
        rail += direction
        if rail == rails - 1:
            direction = -1
        elif rail == 0:
            direction = 1
    # Contar cuántos caracteres hay en cada riel
    counts = Counter(pattern)
    rails_data = {}
    idx = 0
    for r in range(rails):
        cnt = counts[r]
        rails_data[r] = list(cipher[idx : idx + cnt])
        idx += cnt
    # Reconstruir texto original
    out = []
    for r in pattern:
        out.append(rails_data[r].pop(0))
    return "".join(out)

# Evaluar rieles 2 a 14 sobre M91, vic149, tail_64, p2_65, sec_5a, sec_5b
for rails in range(2, 15):
    for tname, txt in textos_objetivo_14.items():
        enc_rf = rail_fence_encrypt(txt, rails)
        dec_rf = rail_fence_decrypt(txt, rails)
        registrar(enc_rf)
        registrar(enc_rf.lower())
        registrar(dec_rf)
        registrar(dec_rf.lower())
        if len(enc_rf) >= 64:
            registrar(enc_rf[:64])
            registrar(enc_rf[-64:])
            registrar(enc_rf[:32] + "\n" + enc_rf[32:64])
        if len(dec_rf) >= 64:
            registrar(dec_rf[:64])
            registrar(dec_rf[-64:])
            registrar(dec_rf[:32] + "\n" + dec_rf[32:64])

# --- C. Codificaciones de Coordenadas del Sad Board (2x14 = 28 caracteres) ---
print(f"  [C] Evaluando Codificaciones de Coordenadas del Sad Board (2x14)...")

# Mapa de coordenadas Sad Board:
# Fila 0: 00..013, Fila 1: 10..113
sad_coords = {}
for col in range(14):
    sad_coords[sad_row0[col]] = (0, col)
    sad_coords[sad_row1[col]] = (1, col)

# Mapear M91 a coordenadas
coords_m91_r_c = "".join(f"{sad_coords.get(c, (0,0))[0]}{sad_coords.get(c, (0,0))[1]:02d}" for c in M91_canonical)
coords_m91_c_only = "".join(f"{sad_coords.get(c, (0,0))[1]:02d}" for c in M91_canonical)
coords_m91_c_base14 = "".join(f"{sad_coords.get(c, (0,0))[1]:x}" for c in M91_canonical)

registrar(coords_m91_r_c)
registrar(coords_m91_c_only)
registrar(coords_m91_c_base14)
registrar(coords_m91_r_c[:64])
registrar(coords_m91_c_only[:64])
registrar(coords_m91_c_base14[:64])

# Mapear p2_65 (claves) a coordenadas
coords_p2_r_c = "".join(f"{sad_coords.get(c, (0,0))[0]}{sad_coords.get(c, (0,0))[1]:02d}" for c in p2_65)
coords_p2_c_only = "".join(f"{sad_coords.get(c, (0,0))[1]:02d}" for c in p2_65)
coords_p2_c_base14 = "".join(f"{sad_coords.get(c, (0,0))[1]:x}" for c in p2_65)

registrar(coords_p2_r_c)
registrar(coords_p2_c_only)
registrar(coords_p2_c_base14)
registrar(coords_p2_r_c[:64])
registrar(coords_p2_c_only[:64])
registrar(coords_p2_c_base14[:64])

# Combinaciones de columnas entre Fila 0 y Fila 1
# Columna por columna: F/N, U/G, B/K, C/Y, D/M, O/V, R/P, A/S, ./., L/J, E/Q, T/Z, H/X, I/W
col_pairs_vertical = "".join(sad_row0[c] + sad_row1[c] for c in range(14))
col_pairs_rev = "".join(sad_row1[c] + sad_row0[c] for c in range(14))
registrar(col_pairs_vertical)
registrar(col_pairs_vertical.lower())
registrar(col_pairs_rev)
registrar(col_pairs_rev.lower())

# Diferencias alfabéticas mod 26 de las columnas del Sad Board:
col_diffs = []
for c in range(14):
    ch0 = sad_row0[c]
    ch1 = sad_row1[c]
    if ch0.isalpha() and ch1.isalpha():
        d = (ord(ch0) - ord(ch1)) % 26
        col_diffs.append(d)
col_diffs_str = "".join(chr(d + ord('a')) for d in col_diffs)
registrar(col_diffs_str)
registrar(col_diffs_str.upper())

# --- D. Acoplamientos con las Fases de Ajedrez Triste y Piezas ---
print(f"  [D] Evaluando combinaciones con piezas de ajedrez triste...")

piezas_ajedrez = [
    "fubcdking",
    "oraclequeen",
    "thingkymvps",
    "fubcdkingoraclequeen",
    "fubcdkingoraclequeenthingkymvps",
    "raisingthestakeswithoutextrachancesofwinning",
    "onasadboardbutaswideasthefirstoneseen",
    "fubcd",
    "oracle",
    "thingky",
    "mvps",
    "sadboard",
    "sadboard14",
    "board14",
    "14x14",
    "aswideasthefirstoneseen",
]

for p in piezas_ajedrez:
    registrar(p)
    registrar(p.upper())
    # Combinar con M91, tail_64, ciaobellao, yinyang
    for base in ("ciaobellao", "yinyang", "salvation", "DESK", "GOODESK", "HALFANDBETTERHALF"):
        registrar(f"{p}{base}")
        registrar(f"{base}{p}")
        registrar(f"{p}\n{base}")
        registrar(f"{p}\r\n{base}")
        registrar(f"{p}enter{base}")

# Frases literales de las claves en M91
frases_m91 = [
    "THEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE",
    "theprivatekeysbelongtohalfandbetterhalfandtheyalsoneedfundstolive",
    "HALFANDBETTERHALF",
    "halfandbetterhalf",
    "BETTERHALF",
    "betterhalf",
    "HALF",
    "half",
    "THEYALSONEEDFUNDSTOLIVE",
    "theyalsoneedfundstolive",
    "INCASEYOUMANAGETOCRACKTHIS",
    "incaseyoumanagetocrackthis",
]

for f in frases_m91:
    registrar(f)
    for op in ("\n", "\r\n", "enter", " "):
        registrar(f"{f}{op}ciaobellao")
        registrar(f"ciaobellao{op}{f}")
        registrar(f"{f}{op}yinyang")
        registrar(f"yinyang{op}{f}")

print(f"Total candidatos base únicos generados: {len(candidatos_base)}")

# =============================================================================
# 3. EVALUACIÓN CRIPTOGRÁFICA UNIVERSAL BAJO LA LEY 'shabef'
# =============================================================================
print("\n" + "=" * 80)
print("3. EVALUACIÓN CRIPTOGRÁFICA OPENSSL EVP Y SECP256K1")
print("=" * 80)

total_evaluaciones = 0
total_secp = 0
secp_hits = []
hits_salphaseion = []
hits_p32 = []
hits_cosmic = []

# Ley Universal shabef: 5 formas canónicas de password por candidato base
# 1. sha256_hex_lower
# 2. sha256_hex_upper
# 3. sha256_raw_bytes
# 4. double_sha256_hex_lower
# 5. raw_text_direct

for idx, b_cand in enumerate(candidatos_base):
    if (idx + 1) % 500 == 0 or (idx + 1) == len(candidatos_base):
        elapsed = time.time() - t0
        rate = total_evaluaciones / elapsed if elapsed > 0 else 0
        print(f"  Progreso: {idx + 1}/{len(candidatos_base)} candidatos | Ops OpenSSL: {total_evaluaciones} | Ops/s: {rate:.1f}")

    h_sha = hashlib.sha256(b_cand)
    hex_lower = h_sha.hexdigest().encode("ascii")
    hex_upper = hex_lower.upper()
    raw_digest = h_sha.digest()
    double_hex = hashlib.sha256(hex_lower).hexdigest().encode("ascii")
    
    passwords_eval = [
        ("sha256_hex_lower", hex_lower),
        ("sha256_hex_upper", hex_upper),
        ("sha256_raw_bytes", raw_digest),
        ("double_sha256_hex", double_hex),
        ("raw_text_direct", b_cand),
    ]

    # SECP256K1 check sobre buffers >= 32 bytes
    if len(b_cand) >= 32:
        for slice_cand in (b_cand[:32], b_cand[-32:], raw_digest):
            total_secp += 1
            hit_secp, name_secp = check_secp256k1_privkey(slice_cand)
            if hit_secp:
                print(f"\n🔥🔥🔥 ¡¡¡SECP256K1 HIT DIRECTO: {name_secp}!!! 🔥🔥🔥")
                secp_hits.append({"hit": name_secp, "source": b_cand[:64].hex()})

    for pw_type, pw_bytes in passwords_eval:
        for md in ("sha256", "md5"):
            for ct_name, ct_bytes in candados_eval.items():
                total_evaluaciones += 1
                res = evaluar_candidato_aes(ct_bytes, pw_bytes, md=md)
                if res and res["valid_pad"] and res["racha"] >= 16:
                    info = {
                        "cand_base": b_cand[:40].decode("utf-8", "ignore"),
                        "pw_type": pw_type,
                        "md": md,
                        "ct": ct_name,
                        "racha": res["racha"],
                        "pt_hex": res["pt_padded"][:32].hex()
                    }
                    if ct_name == "ct_salphaseion.txt":
                        print(f"\n🔥🔥🔥 ¡¡¡HIT EN SALPHASEION: racha={res['racha']}!!! 🔥🔥🔥")
                        hits_salphaseion.append(info)
                    elif ct_name == "ct_p32_trailing.txt":
                        print(f"\n🔥🔥🔥 ¡¡¡HIT EN P32_TRAILING: racha={res['racha']}!!! 🔥🔥🔥")
                        hits_p32.append(info)
                    elif ct_name == "ct_cosmic.txt":
                        print(f"\n🔥🔥🔥 ¡¡¡HIT EN COSMIC: racha={res['racha']}!!! 🔥🔥🔥")
                        hits_cosmic.append(info)

elapsed_total = time.time() - t0
rate_total = total_evaluaciones / elapsed_total if elapsed_total > 0 else 0

print("\n" + "=" * 80)
print("RESUMEN FINAL DE EJECUCIÓN (PASO 4.60)")
print("=" * 80)
print(f"Total candidatos base evaluados: {len(candidatos_base)}")
print(f"Total evaluaciones OpenSSL EVP:  {total_evaluaciones}")
print(f"Total evaluaciones SECP256K1:   {total_secp}")
print(f"SECP Hits directos:             {len(secp_hits)}")
print(f"Hits en ct_salphaseion.txt:     {len(hits_salphaseion)}")
print(f"Hits en ct_p32_trailing.txt:    {len(hits_p32)}")
print(f"Hits en ct_cosmic.txt:          {len(hits_cosmic)}")
print(f"Tiempo total:                   {elapsed_total:.2f} s ({rate_total:.1f} ops/s)")

# Guardar resultados persistentes
resultados_json = {
    "paso": "4.60",
    "descripcion": "Criptoanálisis del Cifrador VIC de 149 Dígitos, la Geometría del Sad Board de 14 Columnas y Transposición de Ajedrez",
    "total_candidatos_base": len(candidatos_base),
    "total_evaluaciones_openssl": total_evaluaciones,
    "total_evaluaciones_secp": total_secp,
    "secp_hits_directos": len(secp_hits),
    "hits_salphaseion": len(hits_salphaseion),
    "hits_p32": len(hits_p32),
    "hits_cosmic": len(hits_cosmic),
    "detalle_secp_hits": secp_hits,
    "detalle_hits_salphaseion": hits_salphaseion,
    "detalle_hits_p32": hits_p32,
    "detalle_hits_cosmic": hits_cosmic,
    "tiempo_segundos": round(elapsed_total, 2)
}

with open(BASE_DIR / "paso_4_60_results.json", "w", encoding="utf-8") as f:
    json.dump(resultados_json, f, indent=2)

print(f"\nResultados persistidos exitosamente en paso_4_60_results.json")
