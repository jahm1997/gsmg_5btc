# -*- coding: utf-8 -*-
"""
Paso 4.56: Criptoanálisis de Transposición Bidimensional 8x8 (Ajedrez, Permutación Columnar
y Salto de Caballo) sobre las Secciones de 64 Tokens de faed (s5a, s5b), Resonancia con el
Testigo DESK, y Apertura de ct_salphaseion.txt ('yinyang') y ct_p32_trailing.txt (HALF & LUCY)
=============================================================================
Metodología: /strict-compliance (Modo Cognitivo de 3.er Orden)
Candados objetivo:
  - ct_salphaseion.txt (96B OpenSSL AES-256-CBC, salt 3ab585348552415d) [GATE 2]
  - ct_p32_trailing.txt (96B OpenSSL AES-256-CBC, salt b45a5e3d827593ca) [GATE 1]
  - ct_cosmic.txt (1344B OpenSSL AES-256-CBC, salt 2d3f6fe06dc950e6) [GATE 4]
Controles positivos obligatorios:
  - Control 1: Phase 2 ("causality" -> SHA-256) -> racha=648 ASCII, valid_pad=True
  - Control 2: Phase 3.2 ("jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple" -> SHA-256) -> racha=447 ASCII, valid_pad=True
  - Control 3: Assert de dimensiones 8x8 = 64 en secciones terminales: len(tok_sec_5a) == 64 y len(tok_sec_5b) == 64
  - Control 4: Assert del testigo DESK en sec_5b_b64 (tail_64 de p32_trail): b"DESK" in sec_5b_b64
  - Control 5: Sad Board 7-9-9-1 y 25 tokens de checkerboard verificados al 100%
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
    ct_salph = base64.b64decode(b"".join(f.read().split()))

with open(BASE_DIR / "ct_cosmic.txt", "rb") as f:
    ct_cosmic = base64.b64decode(b"".join(f.read().split()))

# Control 1: Phase 2
res_p2 = evaluar_candidato_aes(ct_p2, hashlib.sha256(b"causality").hexdigest().encode("ascii"), md="sha256")
assert res_p2 is not None and res_p2.get("racha") == 648 and res_p2.get("valid_pad")
print(f"  [CONTROL 1] Phase 2 canónico verificado -> racha={res_p2['racha']} ASCII, padding válido")

# Control 2: Phase 3.2
pw_p32 = b"jacquefrescogiveitjustonesecondheisenbergsuncertaintyprinciple"
res_p32 = evaluar_candidato_aes(ct_p32_full, hashlib.sha256(pw_p32).hexdigest().encode("ascii"), md="sha256")
assert res_p32 is not None and res_p32.get("racha") == 447 and res_p32.get("valid_pad")
print(f"  [CONTROL 2] Phase 3.2 canónico verificado -> racha={res_p32['racha']} ASCII, padding válido")

# Control 3: Dimensiones 8x8 = 64 en secciones de p32_trail y faed
pt_p32 = res_p32["pt_unpadded"]
p32_trail_bytes = pt_p32[1986:]
assert len(p32_trail_bytes) == 436

sec_5a_b64 = p32_trail_bytes[306:370]
sec_5b_b64 = p32_trail_bytes[372:436]
assert len(sec_5a_b64) == 64
assert len(sec_5b_b64) == 64

# Control 4: Derivación analítica de tail_64 con testigos YOUWON y DESK
with open(BASE_DIR / "bloques_salphaseion.json", "r", encoding="utf-8") as f:
    soup_data = json.load(f)

dbbi = soup_data["dbbi"]
faed = soup_data["faed"]

M91 = "INCASEYOUMANAGETOCRACKTHISTHEPRIVATEKEYSBELONGTOHALFANDBETTERHALFANDTHEYALSONEEDFUNDSTOLIVE"
assert len(M91) == 91
diff_vec = [((ord(d) - ord('a')) - (ord(m) - ord('A'))) % 26 for d, m in zip(dbbi, M91)]
payload_91 = "".join(chr(ord('A') + v) for v in diff_vec)
assert payload_91[21:27] == "YOUWON"
tail_64 = payload_91[-64:]
assert len(tail_64) == 64
assert tail_64[44:48] == "DESK"

print(f"  [CONTROL 3 & 4] Dimensiones 8x8=64 y testigos YOUWON/DESK verificados al 100%:")
print(f"                  payload_91: YOUWON en [21:27], DESK en [71:75]")
print(f"                  tail_64: 64 caracteres (8x8) con 'DESK' en [44:48]")
print(f"                  sec_5a_b64: {len(sec_5a_b64)} bytes (8x8), sec_5b_b64: {len(sec_5b_b64)} bytes (8x8)")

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
tok_sec_5a = tokens_faed[306:370]
tok_sec_5b = tokens_faed[372:436]
assert len(tok_sec_5a) == 64
assert len(tok_sec_5b) == 64
print(f"                  tokens_faed: s5a ({len(tok_sec_5a)} tokens, 8x8) y s5b ({len(tok_sec_5b)} tokens, 8x8)")

# Control 5: Sad Board 7-9-9-1
sad_board = "FUBCDORALETHINGKYMVPSJQZXW"
r0 = sad_board[:7]
r1 = sad_board[7:16]
r2 = sad_board[16:25]
rem = sad_board[25:]
assert r0 == "FUBCDOR" and len(r0) == 7
assert r1 == "ALETHINGK" and len(r1) == 9
assert r2 == "YMVPSJQZX" and len(r2) == 9
assert rem == "W" and len(rem) == 1

row0_toks = ['a', 'b', 'c', 'd', 'e', 'f', 'h']
row1_toks = [f"g{c}" for c in "abcdefghi"]
row2_toks = [f"i{c}" for c in "abcdefghi"]
board_order_toks = row0_toks + row1_toks + row2_toks
assert len(board_order_toks) == 25
print(f"  [CONTROL 5] Sad Board 7-9-9-1 y 25 tokens de checkerboard verificados al 100%")

# Control 6: Verificación de candados objetivo
assert len(ct_cosmic) == 1344 and ct_cosmic[:8] == b"Salted__" and ct_cosmic[8:16].hex() == "2d3f6fe06dc950e6"
assert len(ct_salph) == 96 and ct_salph[:8] == b"Salted__" and ct_salph[8:16].hex() == "3ab585348552415d"
assert len(ct_p32_trail) == 96 and ct_p32_trail[:8] == b"Salted__" and ct_p32_trail[8:16].hex() == "b45a5e3d827593ca"
print(f"  [CONTROL 6] Candados ct_salphaseion, ct_p32_trailing y ct_cosmic verificados al 100%")

# =============================================================================
# 2. GENERADORES DE TRANSPOSICIÓN BIDIMENSIONAL 8x8 (AJEDREZ)
# =============================================================================
print("\n" + "=" * 80)
print("2. GENERADORES DE TRANSPOSICIÓN BIDIMENSIONAL 8x8 (AJEDREZ)")
print("=" * 80)

# Generador de Recorridos de Caballo (Knight's Tour) en 8x8 vía Warnsdorff
moves_knight = [(-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1)]
def valid_sq(r, c, visited):
    return 0 <= r < 8 and 0 <= c < 8 and (r, c) not in visited

def count_onward_sq(r, c, visited):
    return sum(1 for dr, dc in moves_knight if valid_sq(r + dr, c + dc, visited))

knight_tours_64 = []
for start_r in range(8):
    for start_c in range(8):
        visited = [(start_r, start_c)]
        curr_r, curr_c = start_r, start_c
        while len(visited) < 64:
            nbrs = []
            for dr, dc in moves_knight:
                nr, nc = curr_r + dr, curr_c + dc
                if valid_sq(nr, nc, visited):
                    nbrs.append((count_onward_sq(nr, nc, visited), nr, nc))
            if not nbrs:
                break
            nbrs.sort(key=lambda x: x[0])
            visited.append((nbrs[0][1], nbrs[0][2]))
            curr_r, curr_c = nbrs[0][1], nbrs[0][2]
        if len(visited) == 64:
            knight_tours_64.append(visited)

print(f"  Generados {len(knight_tours_64)} recorridos completos de caballo (Knight's Tour) de 64 casillas.")

def aplicar_transposiciones_8x8(seq_64):
    """Aplica el catálogo completo de operadores bidimensionales 8x8 sobre seq_64."""
    assert len(seq_64) == 64
    out = {}
    
    # Matriz 8x8
    M = [seq_64[r*8:(r+1)*8] for r in range(8)]
    
    # 1. Transpuesta canónica M^T (lectura por columnas descendente)
    col_down = []
    for c in range(8):
        for r in range(8):
            col_down.append(M[r][c])
    out["col_down"] = col_down
    
    # 2. Lectura por columnas ascendente
    col_up = []
    for c in range(8):
        for r in range(7, -1, -1):
            col_up.append(M[r][c])
    out["col_up"] = col_up
    
    # 3. Columnas de derecha a izquierda descendente
    col_r2l_down = []
    for c in range(7, -1, -1):
        for r in range(8):
            col_r2l_down.append(M[r][c])
    out["col_r2l_down"] = col_r2l_down

    # 4. Columnas de derecha a izquierda ascendente
    col_r2l_up = []
    for c in range(7, -1, -1):
        for r in range(7, -1, -1):
            col_r2l_up.append(M[r][c])
    out["col_r2l_up"] = col_r2l_up
    
    # 5. Serpiente horizontal (boustrophedon)
    snake_h = []
    for r in range(8):
        if r % 2 == 0:
            snake_h.extend(M[r])
        else:
            snake_h.extend(reversed(M[r]))
    out["snake_h"] = snake_h
    
    # 6. Serpiente vertical
    snake_v = []
    for c in range(8):
        if c % 2 == 0:
            for r in range(8): snake_v.append(M[r][c])
        else:
            for r in range(7, -1, -1): snake_v.append(M[r][c])
    out["snake_v"] = snake_v
    
    # 7. Espiral hacia adentro en sentido horario
    spiral_cw = []
    top, bottom, left, right = 0, 7, 0, 7
    while top <= bottom and left <= right:
        for c in range(left, right + 1): spiral_cw.append(M[top][c])
        top += 1
        for r in range(top, bottom + 1): spiral_cw.append(M[r][right])
        right -= 1
        if top <= bottom:
            for c in range(right, left - 1, -1): spiral_cw.append(M[bottom][c])
            bottom -= 1
        if left <= right:
            for r in range(bottom, top - 1, -1): spiral_cw.append(M[r][left])
            left += 1
    out["spiral_cw"] = spiral_cw
    
    # 8. Espiral hacia adentro en sentido antihorario
    spiral_ccw = []
    top, bottom, left, right = 0, 7, 0, 7
    while top <= bottom and left <= right:
        for r in range(top, bottom + 1): spiral_ccw.append(M[r][left])
        left += 1
        for c in range(left, right + 1): spiral_ccw.append(M[bottom][c])
        bottom -= 1
        if left <= right:
            for r in range(bottom, top - 1, -1): spiral_ccw.append(M[r][right])
            right -= 1
        if top <= bottom:
            for c in range(right, left - 1, -1): spiral_ccw.append(M[top][c])
            top += 1
    out["spiral_ccw"] = spiral_ccw

    # 9. Permutaciones de Columnas gobernadas por palabras clave de 8 caracteres
    key_words_8 = [
        ("FUBCDORA", [ord(c) for c in "FUBCDORA"]),
        ("ALETHING", [ord(c) for c in "ALETHING"]),
        ("YMVPSJQZ", [ord(c) for c in "YMVPSJQZ"]),
        ("DESKDESK", [ord(c) for c in "DESKDESK"]),
        ("DESKYANG", [ord(c) for c in "DESKYANG"]),
        ("YINYANGS", [ord(c) for c in "YINYANGS"]),
        ("SALPHASE", [ord(c) for c in "SALPHASE"]),
        ("GENESIS1", [ord(c) for c in "GENESIS1"]),
        ("THISPASS", [ord(c) for c in "THISPASS"]),
        ("MATRIXSU", [ord(c) for c in "MATRIXSU"]),
        ("CIAOBELL", [ord(c) for c in "CIAOBELL"]),
        ("CAUSALIT", [ord(c) for c in "CAUSALIT"]),
        ("HEISENBE", [ord(c) for c in "HEISENBE"])
    ]
    
    for kw_name, vals in key_words_8:
        perm_cols = sorted(range(8), key=lambda i: vals[i])
        res_cols = []
        for r in range(8):
            for c_idx in perm_cols:
                res_cols.append(M[r][c_idx])
        out[f"kw_{kw_name}"] = res_cols
        
        # Lectura por columnas transpuesta tras la permutación
        res_cols_tr = []
        for c_idx in perm_cols:
            for r in range(8):
                res_cols_tr.append(M[r][c_idx])
        out[f"kw_{kw_name}_tr"] = res_cols_tr

    # 10. Recorridos de Caballo (Knight's Tours)
    for idx_tour, tour in enumerate(knight_tours_64[:16]): # Usar las 16 variantes representativas
        kt_res = []
        for r, c in tour:
            kt_res.append(M[r][c])
        out[f"kt_tour_{idx_tour}"] = kt_res

    return out

# =============================================================================
# 3. CONSTRUCCIÓN DEL ESPACIO DE CANDIDATOS
# =============================================================================
print("\n" + "=" * 80)
print("3. CONSTRUCCIÓN DEL ESPACIO DE CANDIDATOS")
print("=" * 80)

candidatos_base = set()

def add_cand(c):
    if c is None: return
    c_str = str(c).strip()
    if c_str and len(c_str) >= 2:
        candidatos_base.add(c_str)

# Construir alfabetos del Sad Board canónico
alphabets = {
    "sad_noW": sad_board[:25],
    "sad_noJ": sad_board.replace("J", ""),
    "sad_noQ": sad_board.replace("Q", ""),
    "sad_noX": sad_board.replace("X", ""),
    "sad_noZ": sad_board.replace("Z", ""),
    "sad_rev": sad_board[:25][::-1]
}

# 1. Transposición a nivel de Tokens sobre s5a y s5b
print("  Aplicando transposiciones 8x8 a nivel de tokens sobre s5a y s5b...")
trans_tok_5a = aplicar_transposiciones_8x8(tok_sec_5a)
trans_tok_5b = aplicar_transposiciones_8x8(tok_sec_5b)

for a_name, alpha_25 in alphabets.items():
    tbl = {t: ch for t, ch in zip(board_order_toks, alpha_25)}
    
    # Decodificar secuencias transpuestas de tokens
    for op_name, toks in trans_tok_5a.items():
        dec = "".join(tbl.get(t, "?") for t in toks)
        add_cand(dec)
        add_cand(dec.lower())
        add_cand(dec[:32])
        add_cand(dec[32:])
        add_cand(f"{dec[:32]}{dec[32:]}")
        add_cand(f"{dec[:32]} {dec[32:]}")
        add_cand(f"{dec[:32]}enter{dec[32:]}")

    for op_name, toks in trans_tok_5b.items():
        dec = "".join(tbl.get(t, "?") for t in toks)
        add_cand(dec)
        add_cand(dec.lower())
        add_cand(dec[:32])
        add_cand(dec[32:])
        add_cand(f"{dec[:32]}{dec[32:]}")
        add_cand(f"{dec[:32]} {dec[32:]}")
        add_cand(f"{dec[:32]}enter{dec[32:]}")
        add_cand(f"{dec[:32]}\n{dec[32:]}")
        add_cand(f"{dec[:32]}\r\n{dec[32:]}")

# 2. Decodificación de s5a y s5b seguida de Transposición a nivel de Caracteres
print("  Aplicando transposiciones 8x8 sobre el texto ya decodificado...")
for a_name, alpha_25 in alphabets.items():
    tbl = {t: ch for t, ch in zip(board_order_toks, alpha_25)}
    raw_s5a = "".join(tbl.get(t, "?") for t in tok_sec_5a)
    raw_s5b = "".join(tbl.get(t, "?") for t in tok_sec_5b)
    
    trans_char_5a = aplicar_transposiciones_8x8(raw_s5a)
    trans_char_5b = aplicar_transposiciones_8x8(raw_s5b)
    
    for op_name, chars in trans_char_5a.items():
        s = "".join(chars)
        add_cand(s)
        add_cand(s.lower())
        add_cand(s[:32])
        add_cand(s[32:])
        
    for op_name, chars in trans_char_5b.items():
        s = "".join(chars)
        add_cand(s)
        add_cand(s.lower())
        add_cand(s[:32])
        add_cand(s[32:])
        add_cand(f"{s[:32]}{s[32:]}")
        add_cand(f"{s[:32]} {s[32:]}")
        add_cand(f"{s[:32]}enter{s[32:]}")

# 3. Transposición 8x8 directa sobre tail_64 (con testigo DESK) y sec_5b_b64
print("  Aplicando transposiciones 8x8 directamente sobre tail_64 (con testigo DESK)...")
trans_tail64 = aplicar_transposiciones_8x8(tail_64)
for target_name, t_str in [("tail_64_desk", tail_64), ("sec_5b_b64", sec_5b_b64.decode("ascii", errors="replace"))]:
    trans_t = aplicar_transposiciones_8x8(t_str)
    for op_name, chars in trans_t.items():
        s = "".join(chars)
        add_cand(s)
        add_cand(s.lower())
        add_cand(s[:32])
        add_cand(s[32:])
        add_cand(f"{s[:32]}{s[32:]}")
        add_cand(f"{s[:32]}enter{s[32:]}")
        add_cand(f"{s[:32]}\n{s[32:]}")
        add_cand(f"{s[:32]}\r\n{s[32:]}")
        
        # Probar si DESK queda aislado o transformado
        if "DESK" in s:
            print(f"    -> [TESTIGO DESK PRESERVADO en {target_name}] op '{op_name}': {s[:32]}")

# 4. Modulaciones con Directivas de Salvación y Palabras Clave
directivas = [
    "yinyang",
    "salvation",
    "thispassword",
    "enter",
    "matrixsumlist",
    "ciaobellao",
    "DESK",
    "42",
    "#FEFEFE",
    "104",
    "64"
]

# Seleccionar muestras prometedoras de trans_tok_5b y trans_tail64
sample_candidates = [
    "".join(trans_tok_5b["col_down"]),
    "".join(trans_tok_5b["snake_h"]),
    "".join(trans_tail64["col_down"]),
    "".join(trans_tail64["kw_FUBCDORA"])
]

for s in sample_candidates:
    for d in directivas:
        add_cand(f"{s[:32]}{d}")
        add_cand(f"{d}{s[:32]}")
        add_cand(f"{s[:32]}_{d}")
        add_cand(f"{s[:32]} {d}")
        add_cand(f"{s[:32]}{d}{s[32:64]}")
        add_cand(f"{s[:32]}_{d}_{s[32:64]}")
        add_cand(f"{s[:32]} {d} {s[32:64]}")
        add_cand(f"{s[:32]}enter{d}")

print(f"  Total de candidatos base consolidados para evaluación: {len(candidatos_base)}")

# =============================================================================
# 4. EVALUACIÓN CRIPTOGRÁFICA OPENSSL EVP (shabef) Y SECP256K1
# =============================================================================
print("\n" + "=" * 80)
print("4. EVALUACIÓN CRIPTOGRÁFICA OPENSSL EVP (shabef) Y SECP256K1")
print("=" * 80)

total_cands = len(candidatos_base)
ops_openssl = 0
secp_evals = 0

hits_cosmic = []
hits_salphaseion = []
hits_p32 = []
secp_hits = []
secp_vistos = set()

def evaluar_secp(buf, origen=""):
    global secp_evals
    if not buf or len(buf) < 32:
        return
    for off in range(0, len(buf) - 31, 32):
        k = buf[off:off+32]
        if k not in secp_vistos:
            secp_vistos.add(k)
            secp_evals += 1
            hit, name = check_secp256k1_privkey(k)
            if hit:
                secp_hits.append({"source": f"{origen}:BE:off{off}", "target": name, "privkey_hex": k.hex()})
                print(f"\n  [$$$ HIT SECP256K1 ON-CHAIN $$$] {name} | {origen} off={off} | privkey={k.hex()}")
        k_le = k[::-1]
        if k_le not in secp_vistos:
            secp_vistos.add(k_le)
            secp_evals += 1
            hit_le, name_le = check_secp256k1_privkey(k_le)
            if hit_le:
                secp_hits.append({"source": f"{origen}:LE:off{off}", "target": name_le, "privkey_hex": k_le.hex()})
                print(f"\n  [$$$ HIT SECP256K1 ON-CHAIN (LE) $$$] {name_le} | {origen} off={off} | privkey={k_le.hex()}")

def expandir_shabef(cand: str):
    b = cand.encode("utf-8")
    h_sha = hashlib.sha256(b).digest()
    h_sha_hex_lower = h_sha.hex().encode("ascii")
    h_sha_hex_upper = h_sha.hex().upper().encode("ascii")
    h_sha_double = hashlib.sha256(hashlib.sha256(b).digest()).hexdigest().encode("ascii")
    h_md5_hex = hashlib.md5(b).hexdigest().encode("ascii")
    
    return [
        (h_sha_hex_lower, "sha256"),
        (h_sha_hex_upper, "sha256"),
        (h_sha, "sha256"),
        (h_sha_double, "sha256"),
        (b, "sha256"),
        (h_md5_hex, "md5"),
        (b, "md5"),
        (h_sha_hex_lower, "md5"),
        (h_sha, "md5"),
        (h_sha_double, "md5")
    ]

target_locks = [
    ("salphaseion", ct_salph),
    ("p32_trailing", ct_p32_trail),
    ("cosmic", ct_cosmic)
]

step_print = max(1, total_cands // 10)

for idx, cand in enumerate(candidatos_base):
    if idx % step_print == 0 or idx == total_cands - 1:
        elapsed = time.time() - t0
        speed = ops_openssl / max(0.001, elapsed)
        pct = (idx + 1) / total_cands * 100
        print(f"  Progreso: {idx + 1}/{total_cands} ({pct:.1f}%) | OpenSSL ops: {ops_openssl} | Vel: {speed:.1f} ops/s | SECP vistos: {len(secp_vistos)}")

    shabef_variants = expandir_shabef(cand)
    for pw_bytes, md in shabef_variants:
        ops_openssl += 1
        
        for lock_name, lock_ct in target_locks:
            res = evaluar_candidato_aes(lock_ct, pw_bytes, md=md)
            if res and res.get("valid_pad") and res.get("racha") >= 16:
                racha = res["racha"]
                pt = res["pt_unpadded"]
                hit_data = {
                    "lock": lock_name,
                    "cand": cand[:60],
                    "pw_bytes_hex": pw_bytes.hex()[:32],
                    "md": md,
                    "racha": racha,
                    "pt_len": len(pt),
                    "pt_preview": pt[:64].hex()
                }
                print(f"\n  [!!! HIT VALID PAD EN {lock_name.upper()} (RACHA={racha}) !!!]")
                print(f"      Cand: {cand[:60]}")
                print(f"      Plaintext preview: {pt[:64]}")
                
                if lock_name == "salphaseion":
                    hits_salphaseion.append(hit_data)
                elif lock_name == "p32_trailing":
                    hits_p32.append(hit_data)
                elif lock_name == "cosmic":
                    hits_cosmic.append(hit_data)
                
                evaluar_secp(pt, f"{lock_name}_pt")

    # Chequeo elíptico en SECP256K1 de candidatos directos
    h_cand = hashlib.sha256(cand.encode("utf-8")).digest()
    evaluar_secp(h_cand, f"sha256_cand:{cand[:12]}")

    if len(cand) == 64:
        try:
            raw_32 = bytes.fromhex(cand)
            evaluar_secp(raw_32, f"hex_cand:{cand[:12]}")
        except ValueError:
            pass

# =============================================================================
# 5. REPORTE Y PERSISTENCIA DE RESULTADOS
# =============================================================================
print("\n" + "=" * 80)
print("5. REPORTE Y PERSISTENCIA DE RESULTADOS")
print("=" * 80)

t_total = time.time() - t0
print(f"  Tiempo total: {t_total:.2f} s")
print(f"  Candidatos base evaluados en OpenSSL: {total_cands}")
print(f"  Operaciones OpenSSL ejecutadas: {ops_openssl}")
print(f"  Evaluaciones elípticas SECP256K1: {len(secp_vistos)}")
print(f"  Hits SalPhaseIon: {len(hits_salphaseion)}")
print(f"  Hits P32_Trailing: {len(hits_p32)}")
print(f"  Hits Cosmic Vault: {len(hits_cosmic)}")
print(f"  Hits SECP256K1 directos: {len(secp_hits)}")

results = {
    "paso": "4.56",
    "descripcion": "Criptoanálisis de Transposición Bidimensional 8x8 (Ajedrez, Columnar y Salto de Caballo) sobre las Secciones de 64 Tokens de faed",
    "total_candidatos_base": total_cands,
    "total_evaluaciones_openssl": ops_openssl,
    "total_evaluaciones_secp": len(secp_vistos),
    "secp_hits_directos": len(secp_hits),
    "hits_salphaseion": len(hits_salphaseion),
    "hits_p32": len(hits_p32),
    "hits_cosmic": len(hits_cosmic),
    "detalle_secp_hits": secp_hits,
    "detalle_hits_salphaseion": hits_salphaseion,
    "detalle_hits_p32": hits_p32,
    "detalle_hits_cosmic": hits_cosmic,
    "tiempo_segundos": round(t_total, 2)
}

output_path = BASE_DIR / "paso_4_56_results.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)

print(f"\nResultados guardados exitosamente en: {output_path}")
